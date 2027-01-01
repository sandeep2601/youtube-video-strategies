import { BarChart, LineChart } from 'echarts/charts'
import {
  DataZoomComponent,
  GridComponent,
  LegendComponent,
  MarkLineComponent,
  TooltipComponent,
} from 'echarts/components'
import * as echarts from 'echarts/core'
import type { EChartsCoreOption } from 'echarts/core'
import { CanvasRenderer } from 'echarts/renderers'
import {
  CandlestickSeries,
  ColorType,
  LineSeries,
  LineStyle,
  createChart,
  createSeriesMarkers,
  type IChartApi,
  type SeriesMarker,
  type Time,
  type UTCTimestamp,
} from 'lightweight-charts'
import { useEffect, useRef } from 'react'
import type { ChartData, Histogram, MonteCarlo } from './api'
import { COLORS, dayIso, money, pct } from './format'

echarts.use([
  LineChart,
  BarChart,
  GridComponent,
  TooltipComponent,
  LegendComponent,
  DataZoomComponent,
  MarkLineComponent,
  CanvasRenderer,
])

const INK = '#6d6458'
const LINE = '#eadfce'

function EChart({ option, height, label }: { option: EChartsCoreOption; height: number; label: string }) {
  const box = useRef<HTMLDivElement>(null)
  const chart = useRef<echarts.ECharts | null>(null)

  useEffect(() => {
    if (!box.current) return
    const instance = echarts.init(box.current)
    chart.current = instance
    const observer = new ResizeObserver(() => instance.resize())
    observer.observe(box.current)
    return () => {
      observer.disconnect()
      instance.dispose()
      chart.current = null
    }
  }, [])

  useEffect(() => {
    chart.current?.setOption(option, { notMerge: true })
  }, [option])

  return <div ref={box} style={{ height }} role="img" aria-label={label} />
}

const base = {
  animation: false,
  useUTC: true, // dates arrive as UTC midnight, so they read the same in every time zone
  textStyle: { fontFamily: "'Segoe UI', system-ui, sans-serif", color: INK },
  grid: { left: 74, right: 18, top: 36, bottom: 30 },
}
const axis = {
  axisLine: { lineStyle: { color: LINE } },
  axisLabel: { color: INK },
  splitLine: { lineStyle: { color: LINE } },
}

const compact = (v: number) =>
  `${v < 0 ? '−' : ''}$${Intl.NumberFormat('en-US', { notation: 'compact', maximumFractionDigits: 1 }).format(Math.abs(v))}`

export type Curve = { name: string; days: number[]; values: number[]; color?: string }

export function EquityChart({
  curves,
  log,
  height = 300,
  percent = false,
}: {
  curves: Curve[]
  log?: boolean
  height?: number
  percent?: boolean
}) {
  // runs can cover different dates, so every curve is placed on one shared time axis
  const option = {
    ...base,
    color: COLORS,
    legend: { type: 'scroll', top: 0, left: 0, right: 0, icon: 'roundRect', itemHeight: 3, itemWidth: 16, textStyle: { color: INK } },
    tooltip: { trigger: 'axis', valueFormatter: (v: number) => (percent ? pct(v) : money(v)) },
    xAxis: { type: 'time', ...axis, splitLine: { show: false } },
    yAxis: { type: log ? 'log' : 'value', scale: true, ...axis, axisLabel: { color: INK, formatter: percent ? '{value}%' : compact } },
    dataZoom: [{ type: 'inside', zoomOnMouseWheel: 'ctrl' }],
    series: curves.map((c) => ({
      name: c.name,
      type: 'line',
      showSymbol: false,
      sampling: 'lttb',
      lineStyle: { width: 1.8, color: c.color },
      itemStyle: { color: c.color },
      data: c.days.map((d, i) => [d * 86_400_000, log ? Math.max(c.values[i], 1) : c.values[i]]),
    })),
  }
  return <EChart option={option} height={height} label={`Over time: ${curves.map((c) => c.name).join(', ')}`} />
}

function belowPeak(days: number[], equity: number[], capital: number) {
  let peak = capital
  return equity.map((v, i) => {
    peak = Math.max(peak, v)
    return [days[i] * 86_400_000, -(1 - v / peak) * 100]
  })
}

export function DrawdownChart({ days, equity, capital }: { days: number[]; equity: number[]; capital: number }) {
  const data = belowPeak(days, equity, capital)
  const option = {
    ...base,
    grid: { ...base.grid, top: 12 },
    tooltip: { trigger: 'axis', valueFormatter: (v: number) => pct(v) },
    xAxis: { type: 'time', ...axis, splitLine: { show: false } },
    yAxis: { type: 'value', max: 0, ...axis, axisLabel: { color: INK, formatter: '{value}%' } },
    series: [
      {
        name: 'Below the previous peak',
        type: 'line',
        showSymbol: false,
        sampling: 'min',
        lineStyle: { width: 1.2, color: COLORS[3] },
        itemStyle: { color: COLORS[3] },
        areaStyle: { color: 'rgba(164,69,44,0.16)' },
        data,
      },
    ],
  }
  return <EChart option={option} height={180} label="Drawdown over time" />
}

export function FanChart({ mc, capital }: { mc: Pick<MonteCarlo, 'fan'>; capital: number }) {
  const { fan } = mc
  const line = (key: 'p5' | 'p25' | 'p50' | 'p75' | 'p95', name: string, color: string, width: number, dash = false) => ({
    name,
    type: 'line',
    showSymbol: false,
    lineStyle: { width, color, type: dash ? 'dashed' : 'solid' },
    itemStyle: { color },
    data: fan.x.map((x, i) => [x, fan[key][i]]),
  })
  const low = Math.min(...fan.p5)
  const wide = low > 0 && Math.max(...fan.p95) / low > 8
  const option = {
    ...base,
    legend: { top: 0, left: 0, icon: 'roundRect', itemHeight: 3, itemWidth: 16, textStyle: { color: INK } },
    tooltip: { trigger: 'axis', valueFormatter: (v: number) => money(v) },
    xAxis: { type: 'value', max: fan.x[fan.x.length - 1], ...axis, splitLine: { show: false } },
    yAxis: { type: wide ? 'log' : 'value', scale: true, ...axis, axisLabel: { color: INK, formatter: compact } },
    series: [
      line('p95', 'Best 5%', '#7fa893', 1.2, true),
      line('p75', 'Upper quarter', '#7fa893', 1.2),
      {
        ...line('p50', 'Middle', COLORS[0], 2.4),
        markLine: {
          symbol: 'none',
          silent: true,
          label: { formatter: 'Start', color: INK, position: 'insideEndTop' },
          lineStyle: { color: INK, type: 'dotted' },
          data: [{ yAxis: capital }],
        },
      },
      line('p25', 'Lower quarter', '#c99a86', 1.2),
      line('p5', 'Worst 5%', COLORS[3], 1.2, true),
    ],
  }
  return <EChart option={option} height={320} label={`Range of simulated equity by ${fan.unit}`} />
}

export function HistogramChart({
  hist,
  actual,
  kind,
}: {
  hist: Histogram
  actual: number
  kind: 'money' | 'pct'
}) {
  const show = (v: number) => (kind === 'money' ? compact(v) : `${v.toFixed(0)}%`)
  const total = hist.counts.reduce((a, b) => a + b, 0)
  const nearest = hist.counts.findIndex((_, i) => actual <= hist.edges[i + 1])
  const option = {
    ...base,
    grid: { ...base.grid, left: 48, top: 24 },
    tooltip: { trigger: 'axis', valueFormatter: (v: number) => `${v.toFixed(1)}% of simulations` },
    xAxis: {
      type: 'category',
      data: hist.counts.map((_, i) => show((hist.edges[i] + hist.edges[i + 1]) / 2)),
      ...axis,
    },
    yAxis: { type: 'value', ...axis, axisLabel: { color: INK, formatter: '{value}%' } },
    series: [
      {
        type: 'bar',
        barCategoryGap: '8%',
        itemStyle: { color: kind === 'money' ? '#7fa893' : '#c99a86' },
        data: hist.counts.map((c) => (100 * c) / total),
        markLine: {
          symbol: 'none',
          silent: true,
          label: { formatter: 'This backtest', color: INK },
          lineStyle: { color: '#1c2430', width: 1.5 },
          data: [{ xAxis: nearest < 0 ? hist.counts.length - 1 : nearest }],
        },
      },
    ],
  }
  return (
    <EChart
      option={option}
      height={220}
      label={kind === 'money' ? 'Spread of final equity' : 'Spread of maximum drawdown'}
    />
  )
}

export function PriceChart({ data, focus }: { data: ChartData; focus: number | null }) {
  const box = useRef<HTMLDivElement>(null)
  const chart = useRef<IChartApi | null>(null)

  useEffect(() => {
    if (!box.current) return
    const instance = createChart(box.current, {
      autoSize: true,
      layout: { background: { type: ColorType.Solid, color: '#fffdf8' }, textColor: INK },
      grid: { vertLines: { color: '#f3ebdd' }, horzLines: { color: '#f3ebdd' } },
      timeScale: { timeVisible: data.timeframe !== '1d', borderColor: LINE },
      rightPriceScale: { borderColor: LINE },
      crosshair: { mode: 0 },
    })
    chart.current = instance
    const candles = instance.addSeries(CandlestickSeries, {
      upColor: '#5f9b7f',
      downColor: '#c0705a',
      wickUpColor: '#5f9b7f',
      wickDownColor: '#c0705a',
      borderVisible: false,
    })
    candles.setData(
      data.bars.map(([t, open, high, low, close]) => ({ time: t as UTCTimestamp, open, high, low, close })),
    )
    for (const line of data.lines) {
      const series = instance.addSeries(LineSeries, {
        color: line.color,
        lineWidth: 1,
        title: line.name,
        priceLineVisible: false,
        lastValueVisible: false,
        crosshairMarkerVisible: false,
      })
      series.setData(
        data.bars.map(([t], i) => {
          const value = line.values[i]
          return value == null ? { time: t as UTCTimestamp } : { time: t as UTCTimestamp, value }
        }),
      )
    }
    for (const trade of data.trades) {
      if (trade.exit_time <= trade.entry_time) continue
      const path = instance.addSeries(LineSeries, {
        color: trade.net > 0 ? '#1f5f4a' : '#a4452c',
        lineWidth: 2,
        lineStyle: LineStyle.Dashed,
        priceLineVisible: false,
        lastValueVisible: false,
        crosshairMarkerVisible: false,
      })
      path.setData([
        { time: trade.entry_time as UTCTimestamp, value: trade.entry_price },
        { time: trade.exit_time as UTCTimestamp, value: trade.exit_price },
      ])
    }
    const markers: SeriesMarker<Time>[] = data.trades.flatMap((trade) => [
      {
        time: trade.entry_time as UTCTimestamp,
        position: trade.side > 0 ? ('belowBar' as const) : ('aboveBar' as const),
        shape: trade.side > 0 ? ('arrowUp' as const) : ('arrowDown' as const),
        color: '#1c2430',
        text: `#${trade.id}`,
      },
      {
        time: trade.exit_time as UTCTimestamp,
        position: 'aboveBar' as const,
        shape: 'circle' as const,
        color: trade.net > 0 ? '#1f5f4a' : '#a4452c',
      },
    ])
    markers.sort((a, b) => Number(a.time) - Number(b.time))
    createSeriesMarkers(candles, markers)
    const count = data.bars.length
    instance.timeScale().setVisibleLogicalRange({ from: Math.max(0, count - 260), to: count + 4 })
    return () => {
      instance.remove()
      chart.current = null
    }
  }, [data])

  useEffect(() => {
    const trade = data.trades.find((t) => t.id === focus)
    if (!trade || !chart.current) return
    const at = (time: number) => data.bars.findIndex(([t]) => t >= time)
    const from = at(trade.entry_time)
    const to = at(trade.exit_time)
    const margin = Math.max(20, Math.round((to - from) * 0.6))
    chart.current.timeScale().setVisibleLogicalRange({ from: from - margin, to: to + margin })
  }, [data, focus])

  return (
    <div
      ref={box}
      className="price-chart"
      role="img"
      aria-label={`${data.name} price with ${data.trades.length} trades, to ${dayIso(Math.floor(data.bars[data.bars.length - 1][0] / 86_400))}`}
    />
  )
}
