import type { VideoReport } from '../types'

export const analyzedVideos: VideoReport[] = [
  {
    id: 'xGIa8Vg0PWM',
    title:
      'Growing a $2k Account to $65,662.04 in 30 Days (My Day Trading Strategy)',
    url: 'https://www.youtube.com/watch?v=xGIa8Vg0PWM',
    channel: 'Ross Cameron - Warrior Trading',
    published: 'Aug 5, 2026',
    duration: '59:08',
    views: '855,812',
    likes: '27,725',
    comments: '1,283',
    status: 'ready',
    summary:
      'A full-length momentum day-trading class released on day 30 of a small-account challenge. Cameron says he reset an account to $2,000 and finished at $65,662.04, then teaches the five-step process using the same-day YXT squeeze.',
    verdict:
      'Useful as a structured lesson in stock selection, pullback entries, exits, and journaling. The 30-day return is a self-reported expert outlier, not a typical or expected result.',
    stats: [
      { label: 'Claimed start', value: '$2,000' },
      { label: 'Claimed day-30 balance', value: '$65,662' },
      { label: 'Claimed 30-day return', value: '+3,183%' },
      { label: 'Claimed red days', value: '2' },
      { label: 'Audited gains through 2025', value: '$18.81M' },
      { label: 'YXT Aug 5 high', value: '+1,136%' },
    ],
    chapters: [
      {
        time: '0:00',
        title: 'Introduction',
        detail: 'Credentials, $2k-to-$65k claim, simulator warning',
      },
      {
        time: '2:49',
        title: 'Course overview',
        detail: 'Five steps, charity, PDF downloads',
      },
      {
        time: '5:05',
        title: 'Stock selection',
        detail: 'Scanners, relative volume, five pillars',
      },
      {
        time: '22:33',
        title: 'Entry patterns',
        detail: 'First pullback, VWAP, 9 EMA, crossing candle',
      },
      {
        time: '26:08',
        title: 'Risk management',
        detail: 'Stop at pullback low, 2:1 reward-to-risk',
      },
      {
        time: '30:22',
        title: 'Confidence loop',
        detail: 'Accuracy, profit/loss ratio, weekly consistency',
      },
      {
        time: '37:47',
        title: 'Execution',
        detail: 'Level 2, YXT entry at $7.60, pop quiz',
      },
      {
        time: '42:55',
        title: 'Exits and walk-away rules',
        detail: 'Tape, hidden seller, daily stop rules',
      },
      {
        time: '47:12',
        title: 'Performance metrics',
        detail: 'TraderVue review and journaling',
      },
      {
        time: '53:47',
        title: 'Close',
        detail: 'Keep it simple, trial pitch, risk disclaimer',
      },
    ],
    overview: [
      'The video is both a lesson and a sales funnel. It teaches a momentum process, then points viewers to PDFs, a 2-week Warrior Trading trial, Day Trade Dash scanners, a live room, and paid courses.',
      'Cameron says he reset a brokerage account to $2,000, traded for 30 days, and finished at $65,662.04. A follow-up Day 32 recap later said the same Schwab small account was a little over $68,000.',
      'If day 30 was over 44%, implied equity before that day was about $45,600. The finish was no longer a true $2,000-account demonstration.',
      'Challenge profits are described as donated to U.S. children’s hospitals, with more than $427,000 raised and 40 hospitals cited in this video.',
      'He repeatedly says results are not typical and that viewers should prove the process in a simulator before using real money.',
    ],
    strategyDefinition:
      'Buy the first clean pullback on the day’s strongest low-float gainer, risk a defined amount to the pullback low, and sell when momentum breaks. Then stop trading once the day’s edge or the trader’s window is gone.',
    strategySteps: [
      {
        title: '1. Stock selection',
        body: 'Scan in real time for names already moving. Four pillars measure demand. The fifth measures supply. Beginners are told to want at least four of five.',
        rows: [
          {
            label: 'Relative volume',
            value: 'At least 5× the 50-day average; 20× shortens the list',
          },
          {
            label: 'Total volume',
            value: 'Prefer millions of shares, not a few hundred thousand',
          },
          {
            label: 'Price and move',
            value:
              'Best results cited on $2–$20 names; gap of 2%+ helps; up 10–30%+ shows demand',
          },
          {
            label: 'Catalyst',
            value:
              'Breaking news preferred; waived only if the stock is the obvious leading gainer',
          },
          {
            label: 'Float',
            value: 'Prefer under 20 million shares; lower is treated as better',
          },
        ],
      },
      {
        title: '2. First-pullback entry',
        body: 'Do not chase the first spike. Wait for a controlled dip, then buy the first candle to make a new high.',
        rows: [
          { label: 'Retrace', value: 'Stay within about 50% of the impulse' },
          {
            label: 'Volume',
            value: 'Green candles should carry more volume than red candles',
          },
          { label: 'Location', value: 'Hold above VWAP and the 9 EMA' },
          { label: 'Wicks', value: 'Prefer no large topping tail on the squeeze' },
          {
            label: 'No pattern',
            value: 'If no clean pullback forms, take no trade',
          },
        ],
      },
      {
        title: '3. Level 2 confirmation',
        body: 'Use the order book as the last yes/no. Watch half-dollar and whole-dollar levels, resting size, and whether buying is actually lifting the price. A flashing order that vanishes is weaker evidence than size that stays.',
      },
      {
        title: '4. Exits and walk-away rules',
        body: 'Hold while the squeeze works. Do not sell just because the first profit target printed. Exit when momentum breaks, and stop for the day when the edge or the personal window is gone.',
        rows: [
          {
            label: 'Trade exits',
            value:
              'Large or hidden seller, burst of red tape, failed pop, slowing buying, topping-tail or red candle, or the hard stop',
          },
          {
            label: 'Daily stops',
            value:
              'Give back half the day, hit max loss, leave the best window, run out of A-quality names, or see pops fail',
          },
          {
            label: 'Hard rule',
            value: 'Do not come back after walking away',
          },
        ],
      },
      {
        title: '5. Journal every trade',
        body: 'Record every trade. After the session, sort winners and losers, then check time of day, entry quality, and whether exits were respected. Keep what the metrics support. Drop chase entries, late-day trades, and stubborn holds.',
      },
    ],
    tradeExample: [
      {
        stage: 'Find',
        action: 'Scanner alert on a stock already moving',
        example: 'YXT up about 76%, thin early volume, unclear catalyst',
      },
      {
        stage: 'Qualify',
        action: 'Check the five pillars and whether it is an obvious leader',
        example: 'Price, volume, % change, and float passed; news did not',
      },
      {
        stage: 'Wait',
        action: 'Let the first squeeze happen and watch for a seller',
        example: 'He skipped the first dip because $6 kept rejecting',
      },
      {
        stage: 'Enter',
        action: 'Buy the first new high, with the stop already defined',
        example: '5,000 shares at $7.60, stop $7.45, risk $750',
      },
      {
        stage: 'Manage',
        action: 'Hold while the squeeze continues',
        example: 'Target was $8.00–$8.50; he held for the continuation',
      },
      {
        stage: 'Exit',
        action: 'Scale or flatten when an exit indicator appears',
        example: 'Sold $10.10, then $9.79, then $9.00 after the $11.69 topping tail',
      },
    ],
    factChecks: [
      {
        claim: '$2,000 grew to $65,662.04 in 30 days',
        check:
          'Shown on camera and continued in the Day 32 recap. No public broker statement isolated to this challenge account was found.',
        status: 'self-reported',
      },
      {
        claim:
          'More than $20 million in verified profits; later “over $23 million”',
        check:
          'Warrior Trading’s accountant report lists $18,810,638 from Jan 1, 2017 through Dec 31, 2025. A TraderVue screen in the video shows $23.54 million. The 2026 audit is due in Q1 2027.',
        status: 'overstated',
      },
      {
        claim: 'YXT rose more than 500% on Aug 5',
        check:
          'Prior close $2.60, high $32.14 (+1,136%), close $23.43 (+801%). The 500% figure is directionally true and conservative.',
        status: 'confirmed',
      },
      {
        claim: 'YXT float was about 2.87 million',
        check:
          'SEC filings around Aug 5–6 put non-affiliate ADS float near 827,000, not 2.87 million.',
        status: 'conflict',
      },
      {
        claim: 'Shopify ran from about $120 to $165 on less than 1 million shares',
        check:
          'SHOP high was $153.88, close $144.24 (+17%), on about 41.5 million shares. The fade happened; the volume figure does not hold.',
        status: 'conflict',
      },
      {
        claim: 'A 2:1 payoff needs only 33% accuracy to break even',
        check:
          'The arithmetic is correct before commissions, slippage, and the fact that stops on low-float names often fill worse than planned.',
        status: 'confirmed',
      },
      {
        claim: 'Two red days in the 30-day challenge',
        check:
          'Stated at the close. The opening graphic is a 90-day gross P&L view and does show red daily bars. The exact challenge ledger was not published with the video.',
        status: 'partial',
      },
      {
        claim:
          'Challenge profits donated; more than $427,000 raised; 40 children’s hospitals',
        check:
          'Repeated across the series. The Day 32 recap later said more than $442,000 and 42 hospitals. No independent charity ledger was reviewed.',
        status: 'self-reported',
      },
    ],
    marketTable: [
      {
        item: 'Prior close',
        video: 'Started around $3–$4',
        record: '$2.60 on Aug 4',
      },
      {
        item: 'Scanner alert',
        video: 'Up about 76%, unclear catalyst',
        record: 'No company news found; speculative low-float momentum',
      },
      {
        item: 'Entry / stop',
        video: '$7.60 / $7.45, 5,000 shares, $750 risk',
        record: 'Open $7.32; entry sits inside the day’s range',
      },
      {
        item: 'Day high / close',
        video: 'Over 500%, later over $20',
        record: 'High $32.14, close $23.43',
      },
      {
        item: 'Next day',
        video: 'Not discussed; video posted the same day',
        record: 'Aug 6 close $7.95; most of the spike was gone',
      },
    ],
    risks: [
      'The $2,000 account was reset by an experienced trader who already had tools, hotkeys, and a main account running in parallel.',
      '5,000 shares at $7.60 is $38,000 of stock. That size is unavailable at a true $2,000 start.',
      'YXT was a rare leading-gainer spike. The next day it closed at $7.95.',
      'Low-float names can halt, gap through stops, and reverse in one candle.',
      'The class teaches a 2:1 payoff. The career TraderVue screen in the same video shows average winner $1,678 and average loser $1,687.',
      'In 2022 the FTC sued Warrior Trading over earnings claims used to sell courses. The case settled for $3 million; the defendants neither admitted nor denied the allegations.',
      'Most day traders lose money. Simulator practice is the starting constraint named in the video itself.',
    ],
    gaps: [
      {
        gap: 'Exact position-size formula as the account grows',
        why: 'The class shows dollar risk on one trade, not a full sizing model from $2,000 upward.',
      },
      {
        gap: 'Scale-out recipe',
        why: 'YXT was sold in pieces, but the class does not give a fixed partial-exit schedule.',
      },
      {
        gap: 'Halt and slippage rules',
        why: 'A planned 15-cent stop on a low-float name may not fill as planned.',
      },
      {
        gap: 'Broker and margin constraints',
        why: 'Buying power and broker-specific day-trading rules can block the textbook size.',
      },
    ],
    notes: [
      'Views, likes, and comments were read from the YouTube page on Dec 25, 2026.',
      'This workbook page is analysis of a public video, not investment advice.',
    ],
  },
  {
    id: 'TuXOgkcYw9E',
    title: 'Once you master this strategy, trading becomes EASY',
    url: 'https://www.youtube.com/watch?v=TuXOgkcYw9E',
    channel: 'Tori Trades',
    published: 'Sep 24, 2026',
    duration: '21:01',
    views: '1,074,902',
    likes: '22,837',
    comments: '1,238',
    status: 'ready',
    summary:
      'A 21-minute trend-line class. Tori draws connected rays from the monthly chart down to the 15-minute chart, then buys a crude-oil bounce in TradingView replay and holds until a candle closes through the line.',
    verdict:
      'Clear drawing and exit rules, shown on one winning crude replay. The “cheat code” framing is stronger than the evidence: the example is simulated, the hold lasts several sessions, and a later third-party CL backtest finished only modestly ahead.',
    stats: [
      { label: 'CL replay risk', value: '$420' },
      { label: 'MCL replay risk', value: '$42–$50' },
      { label: 'CL replay result', value: '+$4,000' },
      { label: 'MCL replay result', value: '+$387' },
      { label: 'Channel subscribers', value: '774K' },
      { label: 'Revelio CL test', value: '+27.3%' },
    ],
    chapters: [
      {
        time: '0:00',
        title: 'Introduction to trading',
        detail: 'Cheat-code claim, small accounts, open TradingView',
      },
      {
        time: '0:31',
        title: 'Trend line basics',
        detail: 'Ray tool, swing highs and lows, touch points, slope',
      },
      {
        time: '2:19',
        title: 'Top-down analysis',
        detail: 'Monthly to 15-minute; lines must connect and stay untouched',
      },
      {
        time: '8:53',
        title: 'Understanding price reaction',
        detail: 'Bounce versus violation; enter near the action line',
      },
      {
        time: '10:39',
        title: 'Entering the trade',
        detail: 'Crude 15-minute replay on CL and MCL, stop beyond the line',
      },
      {
        time: '14:04',
        title: 'Managing trades and exits',
        detail: 'Trail under swing lows; exit when a candle closes through',
      },
      {
        time: '20:13',
        title: 'Conclusion and challenge',
        detail: 'Naked chart, same top-down rules, comment the result',
      },
    ],
    overview: [
      'The lesson is a trend-line bounce. Price reaches a line drawn from higher-time-frame swings, the trader buys the hold, and the stop sits on the far side of the line.',
      'She uses TradingView’s ray tool and walks monthly, weekly, daily, 4-hour, 1-hour, and 15-minute charts. Lower time frames get small “slight adjustments.”',
      'The worked example is a replay, not a live broker fill. She steps crude oil bar by bar on CL1! and MCL1!, buys one contract of each, and narrates the open profit.',
      'The description sends viewers to a waitlist, a TradeZella journal link with code TORI20, and TradeStation. It also says she is not a financial adviser and that the video is educational.',
      'On Dec 25, 2026 the channel showed 774K subscribers. The video had been up about three months.',
    ],
    strategyDefinition:
      'Map connected trend lines from the monthly chart down to the trading time frame, enter when price is at or near the line in the trend direction, risk only the distance through that line, and stay in until a candle closes on the other side.',
    strategySteps: [
      {
        title: '1. Draw the ray',
        body: 'Use the ray tool: point A, point B, then the line extends forward. Up lines connect swing lows. Down lines connect swing highs. Capture as many touches as the no-intersection rule allows.',
        rows: [
          {
            label: 'First down line',
            value: 'Start from the highest point on the screen',
          },
          {
            label: 'First up line',
            value: 'Start from the lowest point on the screen',
          },
          {
            label: 'Intersection',
            value: 'A line is invalid if price has already poked through it',
          },
          {
            label: 'Connection',
            value: 'The previous point B, or latest touch, becomes the next point A',
          },
        ],
      },
      {
        title: '2. Top-down markup',
        body: 'Start on the monthly chart for full context, then repeat the same rules on the weekly, daily, 4-hour, 1-hour, and 15-minute charts. Each lower time frame inherits the higher-time-frame lines and may tighten them onto the swing.',
        rows: [
          {
            label: 'Both directions',
            value: 'Mark upward and downward lines on each time frame',
          },
          {
            label: 'Steeper lines',
            value: 'As the trend accelerates, add a steeper line from the last touch',
          },
          {
            label: 'Trading chart',
            value: 'The walkthrough finishes on 15 minutes; the close also allows 1-hour or 5-minute',
          },
        ],
      },
      {
        title: '3. Bounce entry',
        body: 'This video trades respect, not the break. Wait until price is at or near the line. She calls that line the action line once price reacts to it. The replay buys one contract at the market.',
        rows: [
          {
            label: 'Minimum trigger',
            value: 'Price must get at or near the trend line',
          },
          {
            label: 'Long bounce',
            value: 'Buy when price comes down to an upward line and holds',
          },
          {
            label: 'Missed entry',
            value: 'A later return to the same line can be a second entry with the same stop logic',
          },
        ],
      },
      {
        title: '4. Stop beyond the line',
        body: 'The planned loss is the move from the entry through the line. On the CL ticket, entry 81.80 and stop 81.38 is 42 ticks, or $420. The micro version uses the same idea at one-tenth the dollar size, with a slightly wider stop in the narration.',
        rows: [
          { label: 'CL', value: '1,000 barrels; $10 per tick; $1,000 per $1' },
          { label: 'MCL', value: '100 barrels; $1 per tick; $100 per $1' },
          {
            label: 'Stop placement',
            value: 'The stop stays on the far side of the line so a fill means the line broke',
          },
        ],
      },
      {
        title: '5. Trail and exit',
        body: 'Do not exit just because open profit comes back toward breakeven. After each new swing low, raise the stop under that swing, still beyond the line. Close when a candle closes through the line, or when the stop is hit.',
        rows: [
          {
            label: 'Hold rule',
            value: 'Stay in while price respects the action line',
          },
          {
            label: 'Trail',
            value: 'Move the stop under each successive swing low',
          },
          {
            label: 'Exit',
            value: 'Close on a candle close through the line, or let the stop fill',
          },
        ],
      },
    ],
    tradeExample: [
      {
        stage: 'Map',
        action: 'Finish top-down lines on the 15-minute crude chart',
        example: 'CL1! last print 82.16 after the monthly-to-15-minute markup',
      },
      {
        stage: 'Wait',
        action: 'Replay forward until price is at or near the upward line',
        example: 'Price pulls back from the mid-82s toward the green action line',
      },
      {
        stage: 'Enter',
        action: 'Buy one contract at the market with the stop beyond the line',
        example: 'Mon 17 Aug 2026, 12:45 AM: CL long 1 at 81.80, stop 81.38',
      },
      {
        stage: 'Size down',
        action: 'Repeat the same idea on the micro contract',
        example: 'MCL risk quoted at $50, or $42 with a tighter stop',
      },
      {
        stage: 'Manage',
        action: 'Hold through pullbacks and trail under new swing lows',
        example: 'CL open profit later cited near $1,000, then back toward breakeven, then $2,660',
      },
      {
        stage: 'Exit',
        action: 'Close after a candle closes through the line, or on the stop',
        example: 'CL closed manually at a stated +$4,000; MCL stop filled at a stated +$387',
      },
    ],
    factChecks: [
      {
        claim: 'Micro crude is one-tenth the size of the mini',
        check:
          'CME lists CL at 1,000 barrels and MCL at 100 barrels. One CL tick is $10; one MCL tick is $1. “Mini” in the video is the standard CL contract.',
        status: 'confirmed',
      },
      {
        claim: 'CL entry at 81.80 with a $420 loss if the line breaks',
        check:
          'The replay ticket shows CL1! long 1 at 81.80, stop 81.38, 42 ticks. 42 × $10 = $420. The chart stamp is Mon 17 Aug 2026, 12:45 AM.',
        status: 'confirmed',
      },
      {
        claim: 'The crude bounce made $4,000 on CL and $387 on MCL',
        check:
          'Those figures are spoken over a TradingView replay. Just before the close, the CL chart marked about +$4,030 and the MCL chart about +$393. No broker statement is shown.',
        status: 'self-reported',
      },
      {
        claim: '81.80 was a real crude price on that replay date',
        check:
          'September 2026 WTI on Aug 17 traded from 81.50 to 85.04 and settled at 84.50. The 81.80 entry sits inside that session. Later sessions traded back through the mid-85s, which fits a multi-day hold into the stated exit area.',
        status: 'confirmed',
      },
      {
        claim: 'The setup works for smaller accounts and losses stay small',
        check:
          'A $42 MCL stop is small only if it fills. NinjaTrader’s Dec 25, 2026 table lists MCL day margin at $100 and CL day margin at $1,000. CME front-month CL maintenance on Aug 17, 2026 was $8,386 long and $8,278 short. Margin is separate from the stop.',
        status: 'partial',
      },
      {
        claim: 'This is a cheat code with the highest upside and the smallest risk',
        check:
          'One winning replay shows a favorable payoff. It does not measure how often the line fails, and “highest” and “smallest” are sales language. She also calls the idea a “risk-free bingo card,” then defines a stop.',
        status: 'overstated',
      },
      {
        claim: 'The system works on any chart and any time frame',
        check:
          'The rules are chart-agnostic in the telling. The only completed trade is crude oil on 15 minutes after a full top-down pass. The close allows 1-hour or 5-minute execution.',
        status: 'partial',
      },
      {
        claim: 'A later public backtest of these rules',
        check:
          'Revelio Trading’s Nov 25, 2026 manual test used 508 CL trades from 2021 to Nov 2026, one contract, $100,000 start. It finished +27.33% (+$27,330), about 4.21% annualized, with max drawdown a bit over 20% and about 29.5 months underwater. That is one tester’s reading of the rules.',
        status: 'partial',
      },
    ],
    marketTable: [
      {
        item: 'Instrument',
        video: 'Crude oil, then micro crude, both on 15 minutes',
        record: 'TradingView CL1! and MCL1! continuous charts in replay',
      },
      {
        item: 'Context print',
        video: 'Top-down ends at 82.16',
        record: 'Chart header at that step: CL1! close 82.16',
      },
      {
        item: 'Entry',
        video: 'Buy 1 CL at 81.80 when price reaches the line',
        record: 'Ticket stamp Mon 17 Aug 2026, 12:45 AM; CLU26 that day low 81.50, high 85.04, settle 84.50',
      },
      {
        item: 'Initial stop',
        video: '$420 CL risk; MCL risk $50 or $42',
        record: 'CL ticket stop 81.38, 42 ticks. 81.38 is 12 cents under the Aug 17 CLU26 low of 81.50',
      },
      {
        item: 'Hold',
        video: 'Stay in through swings until the line breaks',
        record: 'Exit sequence is several sessions later, clock about 7:21 PM UTC-5, chart axis through the session marked 21',
      },
      {
        item: 'Exit',
        video: 'CL +$4,000 after a close through the line; MCL +$387 on the stop',
        record: 'Nearby chart marks about +$4,030 and +$393. Aug 20 CLU26 low 85.60; Aug 21 front-month low 85.80',
      },
    ],
    risks: [
      'The only completed trade is a replay chosen after the path was already known. It shows the rules on a winner.',
      '“At or near the line,” “close enough,” and “slight adjustments” leave discretion that two traders can apply differently.',
      'The example is held across sessions. Overnight crude can gap through a stop, and the planned $42 or $420 loss can be larger.',
      'A small stop does not set the account size. Day margin and overnight margin sit well above the example risk.',
      'CL is $1,000 per $1. One contract is a large exposure next to a $420 stop.',
      'The video teaches the bounce. A line that breaks is an exit, and the break itself is left for another lesson.',
      'Open profit in the replay fell from about $1,000 back toward breakeven in two candles. The hold rule asks the trader to sit through that.',
      'Revelio’s later CL test stayed profitable overall and still spent about 29.5 months below a prior equity peak. Most of that tester’s net profit arrived in 2026.',
      'Affiliate links for a journal, a broker, and a waitlist sit under a lesson titled as if trading becomes easy.',
    ],
    gaps: [
      {
        gap: 'How close is “near”',
        why: 'Entry is allowed at or near the line, with no tick or percent tolerance.',
      },
      {
        gap: 'Candle close versus first touch',
        why: 'The exit waits for a close through the line. The entry rule does not say whether the touch candle must close first.',
      },
      {
        gap: 'Redraw schedule',
        why: 'Lower time frames change quickly. The video does not say how often to rebuild the lines.',
      },
      {
        gap: 'Size beyond one contract',
        why: 'Both examples use one contract. There is no account-percent risk rule.',
      },
      {
        gap: 'Costs and contract roll',
        why: 'Replay profit ignores commissions, slippage, and the difference between CL1! and a specific delivery month.',
      },
      {
        gap: 'Failed bounces',
        why: 'The class shows the loss as the small stop. It does not show a string of failed lines.',
      },
    ],
    notes: [
      'Views, likes, comments, and the 774K subscriber count were read from the YouTube page on Dec 25, 2026.',
      'Chapter titles follow the video’s chapter list. Entry price, stop, and replay date were checked on the chart frames.',
      'This workbook page is analysis of a public video, not investment advice.',
    ],
  },
  {
    id: 'WZ2DSpOSXgQ',
    title: 'I Finally Reveal My Most EFFECTIVE Day Trading Strategy',
    url: 'https://www.youtube.com/watch?v=WZ2DSpOSXgQ',
    channel: 'Craig Percoco',
    published: 'Nov 29, 2026',
    duration: '23:55',
    views: '144,380',
    likes: '2,407',
    comments: '433',
    status: 'ready',
    summary:
      'A crypto scalping class. Percoco uses a 15-minute chart for context and a 1-minute chart for entries, then walks a Bybit Bitcoin short. He says the same model made $53,799.55 over 30 days with a 25% win rate.',
    verdict:
      'The drawing rules are specific, and the on-camera TradeZella dashboard matches the 30-day total and the 25% win rate. The “most effective” claim rests on a few large winners, 50× leverage, and a sales funnel for tools, a mentorship, and a bootcamp.',
    stats: [
      { label: '30-day journal P&L', value: '$53,800' },
      { label: 'Journal win rate', value: '25%' },
      { label: 'Avg win / avg loss', value: '9.29' },
      { label: 'Largest journal trade', value: '+$35,544' },
      { label: 'Walkthrough open profit', value: '+$11,000' },
      { label: 'Channel subscribers', value: '1.41M' },
    ],
    chapters: [
      {
        time: '0:00',
        title: 'Strategy overview',
        detail: '30-day results, 25% win rate, one model on a few pairs',
      },
      {
        time: '2:19',
        title: 'Chart setup and indicators',
        detail: '1-minute and 15-minute charts, sessions, position tool',
      },
      {
        time: '5:42',
        title: 'Market structure and analysis',
        detail: 'Break of structure, change of character, gaps, prior-day levels',
      },
      {
        time: '12:32',
        title: 'Identifying trading zones',
        detail: 'Discount, 61.8 retracement, sweeps, and order blocks',
      },
      {
        time: '17:30',
        title: 'Entry and trade management',
        detail: 'Gap midpoint entry, stop beyond the block, breakeven, 1:4',
      },
      {
        time: '21:24',
        title: 'Live trade breakdown',
        detail: 'Bybit Bitcoin short, then the $35,000 career-trade claim',
      },
    ],
    overview: [
      'The video is a five-step scalping lesson wrapped around a results pitch. Percoco says he has traded for more than nine years and founded Inevitrade.',
      'The TradeZella dashboard on camera covers Oct 24 through Nov 23, 2026. It shows net P&L of $53,799.55, a 25% win rate, average win about $15.9K, average loss about $1.71K, and a win/loss ratio of 9.29.',
      'The same dashboard shows a mid-period drawdown. November’s first week is marked −$15.8K, the next week +$23.5K, and Nov 20 +$35.5K from one SOLUSD trade.',
      'He tells viewers to master one model on a few pairs. The recent-trade list on that dashboard includes SOLUSD, BTCUSD, and ETHUSD.',
      'The description promotes Inevitrade tools, a mentorship, a Discord, BloFin and Bybit partner links, and Tradeify. It says the links can pay him a commission and that the video is not financial advice.',
    ],
    strategyDefinition:
      'Mark a 15-minute change of character and a stack of discount-zone points of interest, wait for the 1-minute chart to turn, enter at the midpoint of a 1-minute fair value gap, stop beyond the sweep or order block, move to breakeven after a break of structure, and target about 1:4 or the next open 15-minute gap.',
    strategySteps: [
      {
        title: '1. Set the two charts',
        body: 'Use the 15-minute chart as the guide and the 1-minute chart for the entry. Star both time frames, keep the chart colors neutral, and use the long and short position tools to measure risk in R.',
        rows: [
          {
            label: 'Sessions',
            value: 'Mark New York, London, and Asia opens, where volume usually rises',
          },
          {
            label: 'Helpers',
            value: 'LuxAlgo Smart Money Concepts, previous-day high and low, and a fair-value-gap indicator',
          },
          {
            label: 'Manual level',
            value: 'Draw a liquidity inflection line where price kept respecting a level, then broke it',
          },
        ],
      },
      {
        title: '2. Read structure',
        body: 'A break of structure is a new high in an uptrend, or a new low in a downtrend. A change of character is the first break the other way: the last low before a high fails, or the last high before a low fails. That is the early reversal cue.',
        rows: [
          {
            label: 'Uptrend',
            value: 'Higher highs and higher lows, with breaks of structure above the prior high',
          },
          {
            label: 'Change of character',
            value: 'Price takes out the swing that defined the old trend',
          },
          {
            label: 'Prior day',
            value: 'Previous-day high and low are extra points of interest, not a standalone signal',
          },
        ],
      },
      {
        title: '3. Build the 15-minute zone',
        body: 'After a displacement, look for an untapped fair value gap, a pullback into discount, and a liquidity level. A sweep is a push through a level that immediately reverses. An order block is the last opposite candle before that displacement.',
        rows: [
          {
            label: 'Fair value gap',
            value: 'Three candles where the first and third wicks leave a gap',
          },
          {
            label: 'Discount',
            value: 'For a long, prefer the lower half of the move; 61.8% is the preferred retracement',
          },
          {
            label: 'Premium gap',
            value: 'A gap above the midpoint is skipped unless it lines up with the inflection level',
          },
        ],
      },
      {
        title: '4. Enter on the 1-minute chart',
        body: 'Wait for the 15-minute zone to respond and for a 1-minute change of character. Require a 1-minute fair value gap in discount, ideally near the 61.8% retracement. Place the entry at the gap midpoint, which he calls the consequential encroachment level.',
        rows: [
          {
            label: 'Safer stop',
            value: 'Beyond the sweep',
          },
          {
            label: 'Tighter stop',
            value: 'Beyond the order block, if that block sits under the low',
          },
          {
            label: 'Stop rule',
            value: 'The stop belongs outside the high-potential area',
          },
        ],
      },
      {
        title: '5. Manage the open trade',
        body: 'After price makes a new break of structure in the trade’s direction, move the stop to breakeven. The first target is about 1:4. He may instead hold for the next untapped 15-minute fair value gap. A separate trailing method is reserved for the paid bootcamp.',
        rows: [
          {
            label: 'Breakeven',
            value: 'After the confirming break of structure',
          },
          {
            label: 'Primary target',
            value: 'About four times the initial risk',
          },
          {
            label: 'Extended target',
            value: 'The next unmitigated 15-minute fair value gap',
          },
        ],
      },
    ],
    tradeExample: [
      {
        stage: 'Context',
        action: 'Open the Bitcoin perpetual with session markers and a higher-time-frame gap',
        example: 'Bybit BTCUSDT perpetual; the walkthrough uses a 15-second chart beside the 1-minute chart',
      },
      {
        stage: 'Locate',
        action: 'Find the change of character in the discount half of the move',
        example: 'Price is described as sitting near the 61.8% retracement after the turn',
      },
      {
        stage: 'Enter',
        action: 'Short at the gap area with the stop above the local high',
        example: 'Bybit panel: short 20.548 BTC at 69,300.00, cross margin, 50×',
      },
      {
        stage: 'Define risk',
        action: 'Keep the stop beyond the level that would invalidate the idea',
        example: 'Chart stop marked 69,476.1; first target marked 68,628.1, close to 1:4',
      },
      {
        stage: 'Manage',
        action: 'Let the short work and treat a bounce as noise once risk is reduced',
        example: 'Panel later showed mark 68,765.60 and unrealized profit of 11,000 USDT',
      },
      {
        stage: 'Exit',
        action: 'Close, including a mistaken full exit while trying to take a partial',
        example: 'He says the trade made about $10,000 and later reached the drawn target',
      },
    ],
    factChecks: [
      {
        claim: 'The strategy made over $53,000 in the last 30 days',
        check:
          'The TradeZella dashboard dated Oct 24–Nov 23, 2026 shows net P&L of $53,799.55. That is a journal screen, and no exchange statement was shown beside it.',
        status: 'self-reported',
      },
      {
        claim: 'He was wrong on nearly 75% of trades',
        check:
          'The same dashboard shows a 25% trade win rate. Average win is about $15.9K and average loss about $1.71K, so the payoff ratio of 9.29 matches a low win rate.',
        status: 'confirmed',
      },
      {
        claim: 'The biggest trade of his career made $35,000, about 19 times the risk',
        check:
          'The dashboard lists SOLUSD on Nov 20, 2026 at +$35,543.89. Against the stated $2,000 risk unit, that is about 17.8R, not 19R. No separate broker ticket for that Solana trade was shown.',
        status: 'partial',
      },
      {
        claim: 'He lost $15K in a week, then made $23K and $35K',
        check:
          'The November calendar marks week 1 at −$15.8K, week 2 at +$23.5K, and Nov 20 at +$35.5K. The weekly story matches the journal screen.',
        status: 'confirmed',
      },
      {
        claim: 'The walked Bitcoin short made about $10,000',
        check:
          'The Bybit panel showed a 20.548 BTC short at 69,300 and, later, unrealized profit of 11,000 USDT with the mark at 68,765.60. That mark-to-market math matches: 20.548 × 534.40 is about $10,981. The closed fill is spoken as about $10,000. The journal’s Nov 13 BTCUSD line is +$16,552, so that line is not confirmed as the same exit.',
        status: 'partial',
      },
      {
        claim: 'Bitcoin was trading near 69,300 during the walkthrough',
        check:
          'On Nov 13, 2026, Bitcoin traded near $69,300 in the European morning and later printed a day low near $67,500–$67,900. A short from 69,300 toward 68,628 sits inside that day’s range. Nov 20 Bitcoin was near $59,000, so the walkthrough is not the Nov 20 Solana trade.',
        status: 'confirmed',
      },
      {
        claim: 'He focuses on one model, one market, and a few pairs',
        check:
          'The lesson is one model. The journal screen for the same window lists Solana, Bitcoin, and Ethereum trades.',
        status: 'partial',
      },
      {
        claim: 'This is the most effective scalping strategy a viewer will learn',
        check:
          'The video shows rules and one worked short. It does not compare the model with other methods, and the 30-day result depends on a 9.29 payoff ratio plus a few large winners.',
        status: 'overstated',
      },
    ],
    marketTable: [
      {
        item: '30-day window',
        video: 'Over $53,000 in the last 30 days',
        record: 'TradeZella, Oct 24–Nov 23, 2026: net P&L $53,799.55',
      },
      {
        item: 'Win rate',
        video: 'Wrong on nearly 75% of trades',
        record: 'Dashboard trade win rate 25%',
      },
      {
        item: 'November path',
        video: 'Lost $15K in a week, then made $23K and $35K',
        record: 'Calendar: week 1 −$15.8K, week 2 +$23.5K, Nov 20 +$35.5K',
      },
      {
        item: 'Largest trade',
        video: 'About $35,000, called the career best',
        record: 'SOLUSD, Nov 20, 2026: +$35,543.89. SOL that day ranged about $67–$73',
      },
      {
        item: 'Walkthrough entry',
        video: 'Short the Bitcoin gap after the change of character',
        record: 'Bybit BTCUSDT perpetual, short 20.548 BTC at 69,300.00, 50× cross. Nov 13 BTC traded near $69,300',
      },
      {
        item: 'Walkthrough levels',
        video: 'Stop outside the invalidation area; target about 1:4',
        record: 'Chart marks stop 69,476.1 and target 68,628.1. Open panel later showed +11,000 USDT',
      },
    ],
    risks: [
      'A 25% win rate only works if the winners stay many times larger than the losers. The dashboard’s average loss is about $1.71K, and the stated risk unit is $2,000.',
      'The Bybit walkthrough is a 20.548 BTC short on 50× cross leverage. The liquidation price on the panel was 73,591.20, far above the planned stop.',
      'The drawn stop at 69,476.1 is 176.1 points above the 69,300 entry. On 20.548 BTC that stop is about $3,619 of risk, wider than the stated $2,000 unit.',
      'Crypto perpetuals trade through the weekend and can gap or wick through a stop. A planned loss can fill worse than the chart shows.',
      'The live example is a 15-second chart beside the 1-minute chart. The lesson itself teaches 1-minute entries under a 15-minute guide.',
      '“Change of character,” “order block,” and “consequential encroachment” still need a trader to choose the swing, the gap, and the stop.',
      'The mid-period drawdown on the dashboard is real on that screen. A viewer copying the model can hit the losing cluster before the large winner arrives.',
      'Tool, exchange, mentorship, and funded-account links sit under the lesson, and the description says those links can pay a commission.',
      'The Dec 13–15 bootcamp pitch says the fuller trailing method is not in this video. The public lesson stops at breakeven, 1:4, and the next gap.',
    ],
    gaps: [
      {
        gap: 'Exact five-step list',
        why: 'He promises five steps. The narration clearly numbers the zone logic and the entry model, and the rest has to be inferred from the chart process.',
      },
      {
        gap: 'Position size',
        why: 'The walkthrough shows leverage and an entry price. It does not show a simple formula from account size to contract quantity.',
      },
      {
        gap: 'Which swing defines the gap',
        why: 'Several gaps can be on the chart. The premium-gap exception is described only loosely.',
      },
      {
        gap: 'Partial exits',
        why: 'He tries to take a partial and says he flattened the whole trade by mistake. There is no fixed scale-out rule.',
      },
      {
        gap: 'Fees and funding',
        why: 'The Bybit panel shows a funding rate. The $53,799.55 figure is a journal total, and the video does not separate fees.',
      },
      {
        gap: 'Losing examples',
        why: 'The class explains the low win rate, then spends the worked example on a trade that moved in his favor.',
      },
    ],
    notes: [
      'Views, likes, comments, and the 1.41M subscriber count were read from the YouTube page on Dec 25, 2026.',
      'Chapter titles follow the video’s chapter list. Dashboard figures, the Bybit entry, and the open-profit panel were checked on the video frames.',
      'This workbook page is analysis of a public video, not investment advice.',
    ],
  },
  {
    id: 'TFrBZwSBBnY',
    title:
      'How I Use Liquidity Sweeps, Order Blocks and FVGs For PERFECT Entries',
    url: 'https://www.youtube.com/watch?v=TFrBZwSBBnY',
    channel: 'Craig Percoco',
    published: 'Nov 1, 2026',
    duration: '20:25',
    views: '160,764',
    likes: '2,861',
    comments: '799',
    status: 'ready',
    summary:
      'A 20-minute lesson that sequences a liquidity sweep, an order block, a fair value gap, and a liquidity inflection into one New York open entry. Percoco walks the model on Ethereum and MES, then shows Discord notes for larger trailing results.',
    verdict:
      'The chart sequence is teachable and several prices line up with the public tape. The “perfect entries” wording, the $280,000 year-to-date claim, and more than one drawn reward ratio sit apart from the spoken 1:4 plan.',
    stats: [
      { label: 'Claimed 2026 result', value: '$280,000+' },
      { label: 'Claimed experience', value: '9+ years' },
      { label: 'Spoken first target', value: '1:4' },
      { label: 'ETH example date', value: 'Oct 26, 2026' },
      { label: 'MES long date', value: 'Oct 26, 2026' },
      { label: 'Chart PDH distance', value: '7.00R' },
    ],
    chapters: [
      {
        time: '0:02',
        title: 'The combination model',
        detail:
          'He says traders know the pieces and miss the order. He claims over 9 years of trading and a little over $280,000 so far in 2026 from this one model.',
      },
      {
        time: '1:07',
        title: 'Equilibrium and liquidity',
        detail:
          'The market seeks equilibrium. Liquidity is the ability to trade at a price, and key levels collect resting orders.',
      },
      {
        time: '3:35',
        title: 'Liquidity sweep',
        detail:
          'Price runs a prior low or high, takes the resting orders, and displaces back through the level. A break alone is not the signal.',
      },
      {
        time: '4:14',
        title: 'Order block',
        detail:
          'The last candle in the old direction before the engulfing displacement. The block marks where larger players may have stepped in, and it is a stop reference.',
      },
      {
        time: '5:05',
        title: 'Fair value gap',
        detail:
          'Three candles leave a gap. The midpoint is the consequential encroachment. He aims the entry at that midpoint and watches how price reacts there.',
      },
      {
        time: '6:12',
        title: 'Liquidity inflection',
        detail:
          'A trend-line level that kept rejecting price. After a break, the same line can act as the new response area and help choose the gap.',
      },
      {
        time: '7:44',
        title: 'Ethereum open example',
        detail:
          'New York open at 9:30. Sweep, order block, structure shift, gap midpoint, and a spoken 1:4 target. The chart tools show a wider reward than 1:4.',
      },
      {
        time: '13:13',
        title: 'MES long',
        detail:
          'Same sequence on the micro S&P future. A private green diamond marks a buy zone he does not share. He sets the MES drawing at 1:4.',
      },
      {
        time: '16:08',
        title: 'Bearish MES and a 1:3 follow-on',
        detail:
          'The short uses the same sweep and gap logic. The paused short tool is 0.7R. A later long is drawn at 1:3.',
      },
      {
        time: '18:28',
        title: 'Previous-day high and trailing',
        detail:
          'A 15-minute chart marks previous-day high. He says the trade allowed seven units of risk, then shows a Discord 12R note and mentions a 17R Bitcoin result.',
      },
    ],
    overview: [
      'The lesson is a sequencing class: sweep first, then the order block, then the fair value gap, then the inflection that chooses the gap.',
      'The entry he teaches is the gap midpoint. The first spoken target is 1:4. Breakeven comes after a clean close beyond the prior swing.',
      'Worked charts are a Bybit Ethereum perpetual on Oct 26, 2026, and CME MES on Oct 26 and Oct 21, 2026. The examples are TradingView replay, including replay order toasts.',
      'The description sells Inevitrade tools, mentorship, and Discord access, plus BloFin and Bybit partner links. The spoken company name is Enigma Trading.',
      'He closes with a warning: a random fair value gap without a structure shift, a high-impact candle, and an inflection can chop and stop the trade out.',
    ],
    strategyDefinition:
      'Wait for the New York open, let price sweep a key low or high, and require a displacement that leaves an order block and a fair value gap plus a close through the last opposing swing. Enter at the gap midpoint, called the consequential encroachment, only if a liquidity inflection supports that gap. Place the stop outside the order block when that distance is reasonable; otherwise place it beyond the gap-producing candle and give the inflection room. Set the first target at 1:4, move the stop to breakeven after a clean close beyond the prior swing, and use previous-day high on a higher time frame when the trade can run further.',
    strategySteps: [
      {
        title: '1. Mark the open and the structure',
        body: 'He trades the New York Stock Exchange open at 9:30. The chart shows a gray session band, a red 9:30 line, automatic fair value gaps, and break-of-structure and change-of-character markers.',
        rows: [
          {
            label: 'Session',
            value: 'New York open, with the volume pickup after 9:30',
          },
          {
            label: 'Structure shift',
            value: 'A candle close through the last lower high, or the last higher low on a short',
          },
          {
            label: 'Chart helpers',
            value: 'Session shading, gap boxes, and structure labels. A private green diamond is withheld',
          },
        ],
      },
      {
        title: '2. Require the sweep',
        body: 'The first tell is a run through a key level that immediately displaces back. Traders who chase the break are, in his telling, the liquidity that gets taken.',
        rows: [
          {
            label: 'Long sweep',
            value: 'Price trades under a recent low and snaps back above it',
          },
          {
            label: 'Short sweep',
            value: 'Price trades over a recent high and snaps back below it',
          },
          {
            label: 'Failed break',
            value: 'A break that stays through the level is a different market, not this setup',
          },
        ],
      },
      {
        title: '3. Mark the order block and the gap',
        body: 'The order block is the last candle in the old direction before the engulfing displacement. The fair value gap is the three-candle imbalance left by that displacement. The entry he wants is the gap midpoint.',
        rows: [
          {
            label: 'Order block',
            value: 'Last opposite candle before the displacement',
          },
          {
            label: 'Fair value gap',
            value: 'First candle’s wick and third candle’s wick do not overlap',
          },
          {
            label: 'Entry',
            value: 'Midpoint of the gap, the consequential encroachment',
          },
        ],
      },
      {
        title: '4. Use the inflection and place the stop',
        body: 'The liquidity inflection is a line price kept respecting. After the break, he wants that line to support the chosen gap. The stop goes outside the order block if the distance is reasonable. If the block is far away, the stop goes beyond the gap-producing candle, with room for the inflection to respond.',
        rows: [
          {
            label: 'Inflection',
            value: 'Prior rejection line, used as support or resistance after the break',
          },
          {
            label: 'Close stop',
            value: 'Outside the order block when that block sits near the entry',
          },
          {
            label: 'Wider stop',
            value: 'Beyond the gap-producing candle, leaving room past the inflection',
          },
        ],
      },
      {
        title: '5. Target, breakeven, and the higher-time-frame run',
        body: 'The first spoken target is 1:4, and it should also make sense against nearby chart levels. After a clean close beyond the prior swing, he moves the stop to breakeven. For a longer hold he watches previous-day high on the 15-minute chart, and he says trailing can produce much larger multiples.',
        rows: [
          {
            label: 'First target',
            value: 'Spoken plan is 1:4. Several paused drawings use a different ratio',
          },
          {
            label: 'Breakeven',
            value: 'After a clean close beyond the swing that preceded the pullback',
          },
          {
            label: 'Extended target',
            value: 'Previous-day high, especially with a 15-minute gap response',
          },
        ],
      },
    ],
    tradeExample: [
      {
        stage: 'Context',
        action: 'Open the New York session on the 1-minute chart',
        example:
          'First chart is ETHUSDT perpetual, 1-minute, Bybit. Replay stamp on the entry frame reads Mon 26 Oct ’26 10:29',
      },
      {
        stage: 'Sweep',
        action: 'Wait for the run under the low and the displacement back up',
        example:
          'ETH frame shows the sweep, change of character, break of structure, order block, and the inflection line. Chart low is 2,294.25',
      },
      {
        stage: 'Enter',
        action: 'Buy the gap midpoint after the structure close',
        example:
          'ETH axis marks 2,307.74 and 2,307.68. Header print on that frame is 2,310.13, matching the Yahoo ETH-USD 10:25 ET close',
      },
      {
        stage: 'Define risk',
        action: 'Place the stop beyond the level that invalidates the gap',
        example:
          'ETH stop mark is 2,301.77. Tool stop is 5.97, sized so the stop P&L label reads −250.00',
      },
      {
        stage: 'Target',
        action: 'Set the first target and compare it with the spoken 1:4',
        example:
          'The later ETH frame shows risk/reward 6.28 and a target label of 30.30. Those two labels do not describe the same reward',
      },
      {
        stage: 'Futures long',
        action: 'Repeat the sequence on MES and use the 1:4 drawing',
        example:
          'MES buy area 7,684.50, stop toast sell 5 at 7,680.25, target 7,701.50. That drawing is exactly 17 points against 4.25 points of risk',
      },
      {
        stage: 'Short and follow-on',
        action: 'Show the bearish version, then a second long on the same session',
        example:
          'Oct 21 MES short tool is 0.7R. The follow-on long is buy 5 from 7,764.50, stop 7,758.50, target 7,782.50, badge +450.00 USD',
      },
      {
        stage: 'Extend',
        action: 'Hold toward previous-day high when the 15-minute chart agrees',
        example:
          'Chart PDH is 7,714.25. From 7,684.50 with a 4.25 stop, that distance is 7.00R. The 09:45 tool target is 7,707.25, which is 5.35R',
      },
    ],
    factChecks: [
      {
        claim: 'He has made a little over $280,000 so far in 2026 with this combination model',
        check:
          'The opening frame is a talking-head shot. No account statement, broker window, or journal total appears in this video. An Oct 25, 2026 video on the same channel repeats a similar year-to-date figure. That is the same speaker, not an independent record.',
        status: 'self-reported',
      },
      {
        claim: 'He has been trading for over 9 years and founded Enigma Trading',
        check:
          'Both lines are spoken. The description links point to Inevitrade tools, mentorship, and Discord. This video does not show a registration, a track record, or a student count.',
        status: 'self-reported',
      },
      {
        claim: 'The model gives perfect entries and works in every market',
        check:
          'The title and description use “PERFECT.” The worked charts are Ethereum and MES around the New York open. He also says the setup fails when the gap is not a high-impact move with a confirmed structure shift and an inflection.',
        status: 'overstated',
      },
      {
        claim: 'The first target is 1:4, and the Ethereum example tags that area',
        check:
          'He says the Ethereum position is set at 1:4 and that price tags the target. On the later ETH frame the risk/reward label is 6.28 and the stop is 5.97. A separate target label on that frame reads 30.30 (1.32%). 5.97 times 6.28 is 37.49, so the visible labels disagree. A spoken 1:4 from about 2,307.74 with 5.97 of risk is near 2,331.62. Yahoo ETH-USD on Oct 26 printed a 11:20 ET high of 2,339.73, above 2,331.62, and a day high of 2,340.50.',
        status: 'partial',
      },
      {
        claim: 'The Ethereum chart is the Oct 26 New York session',
        check:
          'The replay stamp reads Mon 26 Oct ’26 10:29. Oct 26, 2026 was a Monday. The 10:29 header print of 2,310.13 matches the Yahoo ETH-USD 10:25 ET 5-minute close of 2,310.13. The later frame still shows the 10:29 stamp while the time axis runs past noon, so that stamp is the selected bar, not proof that the last candle is 10:29.',
        status: 'confirmed',
      },
      {
        claim: 'The MES long is a clean 1:4 from the gap response',
        check:
          'On the 10:41 frame the axis shows target 7,701.50, entry 7,684.50, and stop 7,680.25. 17.00 divided by 4.25 is 4.00. The stop toast on the earlier MES frame reads “Stop Loss order placed on CME_MINI:MES1! Sell 5 at 7,680.25.” Yahoo MES=F Oct 26 9:40 ET close is 7,684.50, the same buy price. Five MES contracts at $5 a point make the 4.25-point stop $106.25 and the 17-point target $425.',
        status: 'confirmed',
      },
      {
        claim: 'The MES replay print at 11:11 matches the session tape',
        check:
          'That frame stamps Mon 26 Oct ’26 11:11 and shows sell/buy 7,693.75. Yahoo MES=F 5-minute bars for 11:10 and 11:15 ET close at 7,733.25 and 7,733.75, about 40 points higher. The later video frame rewinds the replay to 10:41, where the header print of 7,722.25 sits within about 4 points of the Yahoo 10:40 close of 7,718.25.',
        status: 'conflict',
      },
      {
        claim: 'The bearish MES example pays a full 1:4',
        check:
          'The short chart is MES on Wed 21 Oct ’26. The paused tool at 10:26 shows stop distance 5.00, target distance 3.50, quantity 20, and risk/reward 0.7. He says the short later pays a full profit. The exact short entry, stop price, and target price were not readable on the axis. Yahoo MES=F Oct 21 low is 7,751.00, and the later chart frame also marks low 7,751.0.',
        status: 'partial',
      },
      {
        claim: 'The follow-on MES long tags a 1:3 target',
        check:
          'The frame shows buy 5 at 7,764.50, stop 7,758.50, target 7,782.50, and a badge of +450.00 USD. Risk is 6.00 points and reward is 18.00 points, so the drawing is 1:3. Five MES contracts times 18 points times $5 is $450. The replay minute was not readable. Yahoo MES=F Oct 21 high is 7,811.75. The 10:00 ET hour high is 7,779.50, and the 11:00 ET hour high is 7,796.75, so 7,782.50 was available later that morning.',
        status: 'confirmed',
      },
      {
        claim: 'Previous-day high let the trade pay seven units of risk',
        check:
          'The 15-minute chart marks PDH at 7,714.25. From 7,684.50, with the 4.25 stop, 7,714.25 is 29.75 points, exactly 7.00R. Friday Oct 23, 2026 MES high on Yahoo is 7,714.50, a quarter point above the chart line. The 09:45 position tool targets 7,707.25, which is 22.75 points, or 5.35R. At 09:55 the chart high is still 7,701.25, below PDH. Yahoo MES=F Oct 26 high is 7,739.50, and the 10:15 ET bar high is 7,718.75, so the public tape later traded through 7,714.50. The 10:23 frame shows axis last 7,713.00 and header 7,717.25, so that replay print is internally split.',
        status: 'partial',
      },
      {
        claim: 'A private-team member made 12R on ETH, and Pronzer made 17R on Bitcoin',
        check:
          'The Discord card from PEN, stamped 19.10.26 17:39, says: “Got my first ever 12R this morning on ETH right at market open....i almost missed it.” The attached chart is too soft to read prices. The 17R Bitcoin line is spoken. Frames checked around that section show the talking head or the MES chart, not the Bitcoin chat. Both results are community messages, not audited fills.',
        status: 'self-reported',
      },
    ],
    marketTable: [
      {
        item: 'ETH session',
        video: 'Ethereum perpetual, New York morning, stamp Mon 26 Oct ’26 10:29',
        record: 'Oct 26, 2026 was a Monday. Yahoo ETH-USD 10:25 ET close 2,310.13 matches the chart print',
      },
      {
        item: 'ETH levels',
        video: 'Entry marks 2,307.74 and 2,307.68; stop 2,301.77; chart low 2,294.25',
        record: 'Yahoo ETH-USD Oct 26 low 2,291.70, high 2,340.50, close 2,320.28',
      },
      {
        item: 'ETH reward labels',
        video: 'Spoken 1:4. Later tool shows stop 5.97, risk/reward 6.28, and a target label of 30.30',
        record: '1:4 from 2,307.74 is about 2,331.62. Oct 26 11:20 ET high 2,339.73. Day high 2,340.50 stayed under 2,345.23',
      },
      {
        item: 'MES 1:4 long',
        video: 'Buy 7,684.50, stop 7,680.25, target 7,701.50, stamp 10:41',
        record: 'Yahoo Oct 26 9:40 close 7,684.50. 10:40 close 7,718.25, within about 4 points of the 10:41 chart print 7,722.25',
      },
      {
        item: 'MES 11:11 print',
        video: 'Replay stamp 11:11, chart 7,693.75, stop toast sell 5 at 7,680.25',
        record: 'Yahoo 11:10 close 7,733.25 and 11:15 close 7,733.75. The chart print is about 40 points lower',
      },
      {
        item: 'Bearish MES',
        video: 'Oct 21 short, tool 0.7R, later print 7,757.00 at 10:35, stop cancelled',
        record: 'Yahoo Oct 21 low 7,751.00. 10:00 ET hour low 7,751.00, close 7,776.25',
      },
      {
        item: 'MES 1:3 long',
        video: 'Buy 5 at 7,764.50, stop 7,758.50, target 7,782.50, badge +450.00 USD',
        record: 'Oct 21 high 7,811.75. 11:00 ET hour high 7,796.75, above 7,782.50',
      },
      {
        item: 'Previous-day high',
        video: 'PDH line at 7,714.25; spoken result is seven units of risk',
        record: 'Friday Oct 23 MES high 7,714.50. Oct 26 10:15 ET high 7,718.75 and day high 7,739.50',
      },
    ],
    risks: [
      'The title promises perfect entries. The close of the same video says a weak gap, a missing structure shift, or a missing inflection can chop the trader out.',
      'The $280,000 figure is spoken over a talking-head shot. A viewer cannot size that result against a statement from this video.',
      'Several paused drawings do not match the spoken 1:4: the Ethereum labels disagree with each other, the bearish tool is 0.7R, and the previous-day-high tool is 5.35R.',
      'The MES frame stamped 11:11 prints about 7,693.75, while the public 5-minute tape is near 7,733. A replay price that far from the tape can make a fill look cleaner than the session was.',
      'Five MES contracts risk $106.25 to the 7,680.25 stop. The same 4.25-point stop on a larger futures size scales in a straight line, and a gap through the stop can fill worse than the toast.',
      'The green diamond buy-zone indicator is shown and then withheld. The public rules still leave the trader to choose the swing, the gap, and the stop.',
      'Discord 12R and 17R notes are screenshots and speech. They are outcomes from other people, shown after the lesson, without fills.',
      'Crypto perpetuals trade outside the cash open and can wick through a stop. MES can gap at the open and around scheduled news.',
      'Tool, mentorship, Discord, BloFin, and Bybit links sit under the lesson. The description says those links can pay a commission, and that the material is not financial advice.',
    ],
    gaps: [
      {
        gap: 'Account proof for the $280,000 claim',
        why: 'The year-to-date figure is spoken. This video does not show the journal, the broker, or the dates behind it.',
      },
      {
        gap: 'Which Ethereum target label is the plan',
        why: 'The spoken target is 1:4. The later frame shows risk/reward 6.28 and a target label of 30.30. Those readings do not describe one reward.',
      },
      {
        gap: 'Bearish entry, stop, and target prices',
        why: 'The short tool shows distances of 5.00 and 3.50. The price-axis labels for that short were covered or too faint to read.',
      },
      {
        gap: 'The 17R Bitcoin chat',
        why: 'He says Pronzer made 17R on Bitcoin. The frames checked around that line do not show the message or a readable Bitcoin chart.',
      },
      {
        gap: 'Position-size rule',
        why: 'MES toasts use 5 contracts, and the 1:3 badge matches that size. The Ethereum tool uses quantity 41.876. There is no account-risk formula.',
      },
      {
        gap: 'The private diamond rules',
        why: 'He says the green diamond marks statistical buy zones and that the private team uses more indicators. Those rules are not in the public lesson.',
      },
      {
        gap: 'Losing examples',
        why: 'The warning section describes a bad fair value gap. The worked examples are chosen because price responded.',
      },
    ],
    notes: [
      'Views, likes, comments, and the 1.41M subscriber count were read from the YouTube page on Dec 25, 2026. The page showed 160,764 views, 2,861 likes, and 799 comments.',
      'YouTube has no chapter list on this video. The time map follows the spoken sections. Chart prices, replay stamps, order toasts, and tool labels were read from HD frames.',
      'Market checks use Yahoo ETH-USD and MES=F daily, hourly, and 5-minute bars. Replay orders and position tools are chart objects, not exchange statements.',
      'This workbook page is analysis of a public video, not investment advice.',
    ],
  },
  {
    id: 'ZVMTeDBmSrI',
    title:
      'I Re-Created A Quant Trading Strategy With Claude Code (Insanely Cool)',
    url: 'https://www.youtube.com/watch?v=ZVMTeDBmSrI',
    channel: 'Lewis Jackson',
    published: 'May 19, 2026',
    duration: '27:15',
    views: '512,334',
    likes: '16,637',
    comments: '679',
    status: 'ready',
    summary:
      'A 27-minute explainer that turns a three-state Markov regime model into a Claude Code skill and a TradingView overlay. Jackson labels each day bull, bear, or sideways from the trailing 20-day return, builds a transition matrix, and says that matrix is how hedge-fund quants trade.',
    verdict:
      'The counting, the transition matrix, and the bull-minus-bear signal are real and teachable. The hedge-fund framing is broader than the method, the stationary-distribution explanation misses the math, and the Bitcoin narration reads the long-run mix as tomorrow’s odds.',
    stats: [
      { label: 'State window', value: '20 days' },
      { label: 'Bull / bear cut', value: '±5%' },
      { label: 'Teaching bull stickiness', value: '80%' },
      { label: 'Bitcoin chart close', value: '$76,703' },
      { label: 'Chart long-run bear mix', value: '42%' },
      { label: 'Spoken signal example', value: '+45%' },
    ],
    chapters: [
      {
        time: '0:00',
        title: 'How quants actually trade',
        detail:
          'He says retail traders and many professionals use charts and feelings, while quants quantify the market. The source he cites is a thread by a quant he calls Rowan.',
      },
      {
        time: '2:08',
        title: 'Defining market states',
        detail:
          'A bull state is a trailing 20-day return of 5% or more. A bear state is −5% or worse. Everything between those cuts is sideways. Every day of the asset history gets a label.',
      },
      {
        time: '4:57',
        title: 'The Markov property',
        detail:
          'He says the next state depends on today’s state. The Little Rock to New York analogy is the explanation. He later softens the claim that the past is irrelevant.',
      },
      {
        time: '6:59',
        title: 'The transition matrix',
        detail:
          'Transitions are counted and turned into a 3×3 grid. Rows are today’s state, columns are tomorrow’s state, and each row adds to 100%.',
      },
      {
        time: '8:04',
        title: 'Stickiness and persistence',
        detail:
          'The diagonal is the chance a state repeats. The teaching grid shows bull-to-bull at 80%, from 16 of 20 bull days.',
      },
      {
        time: '9:53',
        title: 'Squaring the matrix',
        detail:
          'A two-day forecast comes from multiplying the matrix by itself. His spoken shortcut multiplies 80% by 80% and gets 64%.',
      },
      {
        time: '12:12',
        title: 'Stationary distribution',
        detail:
          'He says a 28-day forecast collapses because every path ends near 0.2%. The long-run mix is the destination of that calculation.',
      },
      {
        time: '13:50',
        title: 'Generating trade signals',
        detail:
          'The signal is tomorrow’s bull probability minus tomorrow’s bear probability. His example is 65% minus 20%, or +45%, which he treats as a long and as a size cue.',
      },
      {
        time: '16:31',
        title: 'Walk-forward backtesting',
        detail:
          'He says a normal backtest can learn from the future, and a walk-forward rebuild of the matrix avoids that. He also says he is not entirely sure he fully understands it.',
      },
      {
        time: '18:54',
        title: 'Hidden Markov model',
        detail:
          'He says the ±5% labels are subjective, and a hidden Markov model can assign bull, bear, and sideways from the price history without those labels. Agreement between the two is his green light.',
      },
      {
        time: '21:05',
        title: 'Installing the Claude skill',
        detail:
          'The tutorial pastes an onboarding prompt into Claude Code. The on-screen run installs the skill and says the SPY 10-year matrix, stationary mix, Sharpe, and drawdown printed above.',
      },
      {
        time: '24:53',
        title: 'Pine Script on TradingView',
        detail:
          'The overlay is added to a Bitstamp Bitcoin daily chart, then switched to XRP and Tesla. The Bitcoin tables show the live matrix and the long-run mix.',
      },
    ],
    overview: [
      'The video is a regime-model lesson plus an install demo. It does not place a trade, show a fill, or publish an equity curve.',
      'The ten spoken elements are states, today’s label, the Markov property, the transition matrix, stickiness, matrix powers, the stationary distribution, the bull-minus-bear signal, walk-forward testing, and a hidden Markov model.',
      'The teaching matrix is a worked example with 20 counts in each row. The live example is a Bitstamp Bitcoin daily chart with the Pine overlay set to a 20-day window and ±5% cuts.',
      'The companion GitHub project credits the framework to Roan (@RohOnChain). The narration says Rowan. The install screen says the first SPY run printed the matrix, Sharpe, and drawdown; the frames checked show the completion text, not those figures.',
      'The current description opens with a $29/month academy link and a 10x Challenge link. The spoken tutorial says the free prompts sit on the first description line.',
    ],
    strategyDefinition:
      'Label each day from the trailing 20-day return: bull at +5% or more, bear at −5% or worse, otherwise sideways. Count every day-to-day transition and turn those counts into a 3×3 matrix of probabilities. Read tomorrow’s odds from today’s row. Raise the matrix to a power for a multi-day forecast, and use the long-run mix as the baseline the forecast drifts toward. The trade signal is tomorrow’s bull probability minus tomorrow’s bear probability: positive means long, negative means short, and the size of the gap is the conviction. A walk-forward test rebuilds the matrix with only the history available on each day. A hidden Markov model is the optional second label set.',
    strategySteps: [
      {
        title: '1. Label the regime',
        body: 'Start on the 20th day, when a full lookback exists. The video’s rule uses the trailing 20-day return and the ±5% cuts. The published Python skill uses the close-to-close 20-day return. The Pine overlay on the current repository labels with the 20-day log return.',
        rows: [
          {
            label: 'Bull',
            value: 'Trailing 20-day return of +5% or more',
          },
          {
            label: 'Bear',
            value: 'Trailing 20-day return of −5% or worse',
          },
          {
            label: 'Sideways',
            value: 'Any return between those two cuts',
          },
        ],
      },
      {
        title: '2. Build the transition matrix',
        body: 'Count how often each state is followed by bull, sideways, or bear. Divide each count by the row total. The diagonal is persistence, which he calls stickiness. The teaching grid is an illustration, with 20 counts in every row.',
        rows: [
          {
            label: 'Rows',
            value: 'Today’s state',
          },
          {
            label: 'Columns',
            value: 'Tomorrow’s state',
          },
          {
            label: 'Row total',
            value: 'Each row adds to 100%',
          },
        ],
      },
      {
        title: '3. Forecast further ahead',
        body: 'A one-day forecast is the matrix itself. A two-day forecast is the matrix multiplied by itself. An n-day forecast is the matrix raised to n. As the horizon lengthens, the rows move toward one long-run mix, the stationary distribution.',
        rows: [
          {
            label: 'Two days',
            value: 'Use every path, not only the stay-put diagonal squared',
          },
          {
            label: 'Long run',
            value: 'The stationary mix is the share of time in each state',
          },
          {
            label: 'Spoken 28-day claim',
            value: 'He says the odds become a uniform sliver near 0.2%',
          },
        ],
      },
      {
        title: '4. Turn the odds into a signal',
        body: 'Subtract the bear probability from the bull probability. A positive result is a long bias. A negative result is a short bias. He says a larger gap means a larger position, and that each fund would scale that gap differently.',
        rows: [
          {
            label: 'Worked example',
            value: '65% bull minus 20% bear leaves +45%',
          },
          {
            label: 'Direction',
            value: 'Positive is long, negative is short',
          },
          {
            label: 'Published backtest',
            value: 'The skill takes the sign of the signal, +1, 0, or −1',
          },
        ],
      },
      {
        title: '5. Test without peeking, then add the hidden model',
        body: 'A walk-forward test rebuilds the matrix from history available before the next day, then scores the following day’s return. The hidden Markov model fits states from returns without the ±5% labels. He says a trade is clearer when the hand labels and the hidden labels agree.',
        rows: [
          {
            label: 'Walk-forward',
            value: 'Re-estimate the matrix, then score the next day',
          },
          {
            label: 'Hidden model',
            value: 'Three latent states, labeled afterward by their average return',
          },
          {
            label: 'Tools shown',
            value: 'Claude Code skill and a TradingView Pine overlay',
          },
        ],
      },
    ],
    tradeExample: [
      {
        stage: 'Source',
        action: 'Start from the public framework and the video’s 10-element outline',
        example:
          'Narration credits a quant thread. The GitHub frame shows quant-series / markov-hedge-fund-method',
      },
      {
        stage: 'Label',
        action: 'Mark each day bull, bear, or sideways from the 20-day return',
        example:
          'Rule on screen: 20-day window, bull cut 5%, bear cut 5%. Bitcoin daily chart is Bitstamp',
      },
      {
        stage: 'Count',
        action: 'Turn transition counts into probabilities',
        example:
          'Teaching grid: bull stays bull 80% (16 of 20), sideways stays sideways 50%, bear stays bear 75%',
      },
      {
        stage: 'Signal',
        action: 'Subtract bear odds from bull odds and take the sign',
        example:
          'Spoken example: 65% − 20% = +45%, treated as a long. No position size or fill is shown',
      },
      {
        stage: 'Install',
        action: 'Paste the onboarding prompt and run the SPY demo',
        example:
          'Claude Code screen says the SPY 10-year matrix, stationary mix, Sharpe, and max drawdown printed above. Those figures are not visible on the checked frames',
      },
      {
        stage: 'Overlay',
        action: 'Add the Pine script to the Bitcoin daily chart',
        example:
          'Bitstamp BTCUSD, May 19, 2026 candle: open 76,955, high 77,357, low 76,414, close 76,703',
      },
      {
        stage: 'Read the tables',
        action: 'Separate tomorrow’s row from the long-run mix',
        example:
          'Matrix: bull row 74/13/13, bear row 10/90/0, sideways row 12/1/87. Long-run mix: bull 29%, bear 42%, sideways 29%',
      },
      {
        stage: 'Stop',
        action: 'Treat the overlay as a regime readout, not a completed trade',
        example:
          'He switches the same overlay to XRP and Tesla. No entry, stop, target, or result is shown',
      },
    ],
    factChecks: [
      {
        claim: 'This is how hedge-fund quants actually trade, and it beats a normal trader',
        check:
          'The video shows a three-state regime counter, a matrix, and an install demo. It shows no fund, no live book, and no performance comparison. Regime models are used in quant research. The ±5% bull/bear/sideways rule is one simple specification, not a universal desk process.',
        status: 'overstated',
      },
      {
        claim: 'The source is a quant named Rowan who makes tons of money',
        check:
          'The narration says Rowan. The GitHub project and the install screen credit Roan (@RohOnChain). The income line is spoken. This video shows no compensation record.',
        status: 'partial',
      },
      {
        claim: 'College students who understand this land $650,000 jobs',
        check:
          'Citadel’s university quant posting lists a base salary of $235,000 to $300,000, with bonus on top. Some 2026 new-graduate total-compensation reports at top firms sit near or above $650,000. That figure is a top-of-market package, not the result of learning this matrix.',
        status: 'partial',
      },
      {
        claim: 'The teaching matrix shows 80% bull stickiness, and a two-day bull forecast is 64%',
        check:
          'The finished grid shows bull-to-bull at 80% from 16 of 20 counts, sideways persistence at 50%, and bear persistence at 75%. Each row adds to 100%. Squaring that same matrix gives a two-day bull-to-bull probability of 67.25%, because bull-to-sideways-to-bull and bull-to-bear-to-bull also count. 80% times 80% is 64%, which keeps only the stay-put path.',
        status: 'partial',
      },
      {
        claim: 'A 28-day forecast collapses because every outcome is about 0.2%',
        check:
          'Raising a transition matrix to a high power sends each row toward the stationary mix, not toward a uniform 0.2%. On the teaching matrix, the long-run mix is about 35.6% bull, 26.0% sideways, and 38.4% bear. On the Bitcoin overlay, the long-run mix is 29% bull, 42% bear, and 29% sideways.',
        status: 'conflict',
      },
      {
        claim: 'On the Bitcoin chart, tomorrow has a 29% bull chance, a 42% bear chance, and a 29% sideways chance',
        check:
          'Those three figures are the long-run mix table, labeled steady state. The transition matrix on the same frame is different: from bull, 74% / 13% / 13%; from bear, 10% / 90% / 0%; from sideways, 12% / 1% / 87%. Tomorrow’s odds are one of those rows, not the long-run mix.',
        status: 'conflict',
      },
      {
        claim: 'The Bitcoin overlay is the May 2026 Bitstamp daily chart',
        check:
          'The chart header reads Bitcoin / U.S. Dollar, 1D, Bitstamp. The candle reads open 76,955, high 77,357, low 76,414, close 76,703, down 0.32%. Yahoo BTC-USD on May 19, 2026 opened at 76,954.75 and printed a high of 77,346.87, close to that candle. Yahoo’s low was 76,082.37 and the close was 76,750.91, so the Bitstamp print and the Yahoo print are near each other without matching tick for tick.',
        status: 'partial',
      },
      {
        claim: 'The overlay percentages are the full-history Bitcoin matrix',
        check:
          'A Yahoo BTC-USD rebuild through May 19, 2026, using a 20-day close-to-close return and ±5% cuts, labels that day sideways. From the sideways row, the next-day odds are about 12.5% bull, 10.9% bear, and 76.6% sideways. Persistence is about 89.5% bull, 87.0% bear, and 76.6% sideways. The long-run mix is about 40.6% bull, 27.5% bear, and 31.9% sideways. The Bitstamp overlay shows a stickier sideways row and a 42% long-run bear share. The chart feed, the visible history, and the Pine log-return rule can all move those cells.',
        status: 'partial',
      },
      {
        claim: 'The SPY demo printed the matrix, Sharpe ratio, and max drawdown',
        check:
          'The Claude Code screen says the first SPY 10-year run completed and that those figures printed above. The frames checked show that completion text. The matrix and the performance numbers are off screen. An independent Yahoo SPY rebuild of the published skill rules, 10 years through May 19, 2026, produces a walk-forward Sharpe near 0.08 and a max drawdown near −44.5%. That rebuild is a check of the published rules, not a reading of the hidden terminal.',
        status: 'partial',
      },
      {
        claim: 'Walk-forward testing and the hidden Markov model remove the weak spots',
        check:
          'The published skill does rebuild the matrix from prior labels and scores the next day with the sign of the signal. The same code sizes every trade at +1 or −1, while the video says the gap sets the position size. The hidden model in the skill is fit on daily returns and labeled by average return. The video shows no overlap test and no green-light trade.',
        status: 'partial',
      },
      {
        claim: 'The free prompts are on the first line of the description, and the viewer needs no email',
        check:
          'The public GitHub project is still available and includes the skill notes and the Pine file. The description read on Dec 25, 2026 opens with the $29/month academy link. The player description text checked that day does not contain a GitHub URL.',
        status: 'partial',
      },
    ],
    marketTable: [
      {
        item: 'Teaching matrix',
        video: 'Bull row 80% / 15% / 5%, with counts 16, 3, and 1',
        record: '16/20 = 80%, 3/20 = 15%, 1/20 = 5%. The row adds to 100%',
      },
      {
        item: 'Two-day bull odds',
        video: '80% times 80% = 64%',
        record: 'The same teaching matrix, squared, gives 67.25% bull-to-bull',
      },
      {
        item: 'Bitcoin candle',
        video: 'Bitstamp daily close 76,703 on the overlay frame',
        record: 'Yahoo BTC-USD, May 19, 2026: open 76,954.75, high 77,346.87, low 76,082.37, close 76,750.91',
      },
      {
        item: 'Bitcoin overlay matrix',
        video: 'Bull persistence 74%, bear persistence 90%, sideways persistence 87%',
        record: 'Yahoo full-history rebuild through May 19, 2026: about 89.5%, 87.0%, and 76.6%',
      },
      {
        item: 'Bitcoin long-run mix',
        video: 'Bull 29%, bear 42%, sideways 29%, narrated as tomorrow’s odds',
        record: 'The same frame labels that table as the steady-state mix. Yahoo rebuild mix is about 40.6% / 27.5% / 31.9%',
      },
      {
        item: 'Signal example',
        video: '65% bull minus 20% bear = +45%, a long',
        record: 'The arithmetic matches. No chart on the video uses 65% and 20% as live odds',
      },
      {
        item: 'SPY demo',
        video: 'First run on SPY 10-year; Sharpe and drawdown said to be printed',
        record: 'Checked frames show the completion message. Yahoo SPY 10-year walk-forward Sharpe is about 0.08',
      },
      {
        item: 'Published backtest size',
        video: 'A larger bull-minus-bear gap means more money in the trade',
        record: 'The public skill sets position to the sign of the signal only',
      },
    ],
    risks: [
      'The ±5% cuts and the 20-day window are choices. A nearby threshold can move a day from sideways into bull or bear and change the matrix.',
      'The Markov assumption uses today’s label only. The label already contains 20 days of return, and markets can still depend on a longer path.',
      'A sticky state is a historical frequency. A 90% bear persistence on the overlay still leaves a 10% chance of leaving the bear state the next day.',
      'The spoken stationary explanation treats a long horizon as useless noise. The long-run mix on the overlay is 42% bear, which is a baseline, not a 0.2% forecast.',
      'Short signals and full-size flips are implicit in a negative score. The video does not discuss borrow, funding, fees, or gap risk.',
      'The independent Bitcoin walk-forward on the published rules, through May 19, 2026, has a Sharpe near 0.66 and a max drawdown near −68%. A positive Sharpe on that reconstruction still includes a deep equity decline.',
      'The hidden Markov model can label a state “bear” even when that state’s average return is positive, if it is simply the weakest of the three. The skill notes that caveat.',
      'The install path asks Claude Code to write files and install packages. The on-camera prompt is an agent instruction, and the current repository also offers a plugin install.',
      'Academy, challenge, and social links sit in the description. The lesson itself shows no audited trading result.',
    ],
    gaps: [
      {
        gap: 'A completed trade',
        why: 'The video builds a signal and an overlay. It does not show an entry, a stop, a size, or a closed result.',
      },
      {
        gap: 'The SPY demo numbers',
        why: 'The terminal says the matrix, Sharpe, and drawdown printed above. Those lines are not on the frames checked.',
      },
      {
        gap: 'Costs and shorting rules',
        why: 'The signal can be negative. The lesson does not say how a short is financed or what a round trip costs.',
      },
      {
        gap: 'Which return definition is the rule',
        why: 'The narration adds daily returns, the Python skill uses the 20-day close-to-close return, and the current Pine file uses the 20-day log return.',
      },
      {
        gap: 'The hidden-model confirmation',
        why: 'He says the hand labels and the hidden labels should agree before acting. No chart shows that overlap.',
      },
      {
        gap: 'Position-size formula',
        why: 'He says the probability gap sets the size, then says each fund would scale it differently. No formula is given.',
      },
      {
        gap: 'Out-of-sample result after May 19, 2026',
        why: 'The video’s live chart stops at the recording. It does not show what the signal did afterward.',
      },
    ],
    notes: [
      'Views, likes, comments, and the 250K subscriber count were read from the YouTube page on Dec 25, 2026. The page showed 512,334 views, 16,637 likes, and 679 comments.',
      'Chapter titles follow the video’s chapter list. Matrix cells, the Bitcoin candle, the long-run mix, the GitHub path, and the Claude Code completion text were checked on HD frames.',
      'Independent checks use Yahoo BTC-USD and SPY daily closes, the public GitHub skill notes, and the teaching-matrix counts. Overlay percentages are Bitstamp chart readings.',
      'This workbook page is analysis of a public video, not investment advice.',
    ],
  },
  {
    id: 'LfSeAMzKjwM',
    title:
      'my trading strategy is boring, but it made me $100,000 in 2 months',
    url: 'https://www.youtube.com/watch?v=LfSeAMzKjwM',
    channel: 'Fit Mom Trader',
    published: 'Oct 26, 2026',
    duration: '31:58',
    views: '1,485,339',
    likes: '21,579',
    comments: '833',
    status: 'ready',
    summary:
      'Krista, on the Fit Mom Trader channel, teaches a levels process for MNQ and gold: previous-day high and low, previous-week and prior-session volume profile, and higher-timeframe supply and demand. The New York setups are a failed auction back to the initial-balance midpoint and a trend continuation from that midpoint. Asia trades wait for the Tokyo open and the first two hours of range. She says August prop payouts were $62,000 and September payouts were $42,000.',
    verdict:
      'Useful as a checklist for marking levels, waiting for a reaction, and sizing to a fixed dollar risk. The payout totals on screen add up short of the spoken months, and the chart examples are historical drawings rather than a fill blotter.',
    stats: [
      { label: 'Title claim', value: '$100,000 in 2 months' },
      { label: 'Spoken August payouts', value: '$62,000' },
      { label: 'Spoken September payouts', value: '$42,000' },
      { label: 'August rows on screen', value: '$45,000' },
      { label: 'September rows on screen', value: '$37,000' },
      { label: 'Risk per trade', value: '$200' },
    ],
    chapters: [
      {
        time: '0:00',
        title: 'Trading strategy overview',
        detail: 'Payout claim, levels trader, NQ and gold',
      },
      {
        time: '1:01',
        title: 'Setting up daily levels',
        detail: 'Prior day, weekly profile, session profile, supply and demand',
      },
      {
        time: '7:52',
        title: 'Developing a trading plan',
        detail: 'If-then levels, confluence, wait for the reaction',
      },
      {
        time: '10:48',
        title: 'Initial balance setups',
        detail: 'Failed auction and trend continuation on the first hour',
      },
      {
        time: '18:06',
        title: 'Trading the Asia session',
        detail: 'Tokyo open, two-hour range, sweep or breakout retest',
      },
      {
        time: '25:59',
        title: 'Risk management and rules',
        detail: '$200 risk, position tool, daily loss lockout',
      },
      {
        time: '28:33',
        title: 'When to avoid trading',
        detail: 'Chop, early Asia, power hour, holidays, and news',
      },
    ],
    overview: [
      'The lesson is a preparation routine plus two New York initial-balance trades and one Asia range routine. She marks levels the night before, writes if-then plans, and waits for price to reach a level and react.',
      'Instruments on the charts are MNQ1! and MGC1!. She says she trades NQ and gold. For NQ she builds the prior-session volume profile from 9:30 a.m. to the close. For gold she builds it from the 6:00 p.m. open through the session.',
      'The initial balance is the first 60 minutes, 9:30 to 10:30 a.m. Eastern. She marks the high, the low, and the 50% midpoint, and she uses a New York anchored VWAP from the 9:30 candle as confluence.',
      'A failed auction breaks outside that range, fails to hold, and closes back inside. The target is the midpoint, and the stop sits beyond the recent swing. A trend continuation returns to the midpoint, with VWAP nearby, and targets the opposite extreme.',
      'Asia opens at 6:00 p.m. Eastern. She treats the first hours as low volume, waits for the 8:00 p.m. Tokyo open, and marks the high and low of the first two hours. A sweep and rejection fades the range. A breakout that holds becomes a pullback trade.',
      'Risk is a fixed $200 per trade, sized with the long/short position tool. Her worked example starts from a $50,000 account with $2,000 of drawdown, allows five red days, and caps the day at two losses.',
      'The open promises real trades, wins and losses. The checked frames show historical chart drawings and a gold position-tool sketch. The close is still a chart and a journaling reminder, with no personal fill blotter.',
      'The description links a live masterclass, mentorship, a free course, Discord, Edgeful, Tradezella, and prop-firm referral codes. Those are sales links around the lesson.',
    ],
    strategyDefinition:
      'Mark the previous day’s high and low, the previous week’s value-area high, value-area low, and point of control, and the prior session’s value area. Add 30-minute or higher supply and demand from an aggressive displacement candle, measured from the prior candle body. Write if-then plans at the levels above and below, and wait for a reaction confirmed by the candle and the volume. In New York, trade the first-hour initial balance: fade a failed break back to the midpoint, or join a continuation from the midpoint and anchored VWAP toward the opposite extreme. In Asia, wait for the Tokyo open, mark the first two hours, and trade a rejection or a confirmed breakout retest. Keep dollar risk fixed, lock the day after the loss limit, and stay out of chop, early Asia, unconfirmed breaks, power hour, thin holiday or lunch volume, and major news.',
    strategySteps: [
      {
        title: '1. Mark the prior day and the volume profiles',
        body: 'On the daily chart, draw the previous day high and low. On the 1-minute chart, pull a range volume profile from Sunday 6:00 p.m. to the Friday close and mark the previous-week value-area high, value-area low, and point of control. Then mark the previous session profile: New York hours for NQ, the full session from 6:00 p.m. for gold.',
        rows: [
          {
            label: 'Prep window',
            value: 'She does most of the marking the night before the New York open',
          },
          {
            label: 'Weekly profile',
            value: 'Sunday 6:00 p.m. through the Friday close, on the 1-minute chart',
          },
          {
            label: 'Session profile',
            value: 'NQ uses 9:30 to the close. Gold uses the full session from 6:00 p.m.',
          },
        ],
      },
      {
        title: '2. Add supply and demand, then write if-then plans',
        body: 'On 30 minutes or higher, mark supply or demand from the body high to the body low of the candle before an aggressive engulfing displacement. She uses a free Edgeful supply-and-demand indicator as a double-check. The plan is conditional: a rejection at a level above can be a short, and a reclaim at a level below can be a long. Extra confluence is a profile level sitting on a demand or supply zone.',
        rows: [
          {
            label: 'Bias',
            value: 'Higher-timeframe direction is context. The plan still has a long case and a short case',
          },
          {
            label: 'Trigger',
            value: 'Price has to reach the level and show a reaction',
          },
          {
            label: 'Checks named in the open',
            value: 'The level, the volume, and the candle formation',
          },
        ],
      },
      {
        title: '3. Trade the New York initial balance',
        body: 'From 9:30 to 10:30 a.m. Eastern, mark the high, the low, and the midpoint. A failed auction breaks outside, rejects, and closes back inside; the target is the midpoint and the stop is beyond the recent swing. A trend continuation waits for a return to the midpoint, preferably with the New York anchored VWAP, and targets the opposite extreme. She says the same first-hour idea can be used in Tokyo and London.',
        rows: [
          {
            label: 'Failed auction',
            value: 'Close back inside the range, target the midpoint',
          },
          {
            label: 'Continuation',
            value: 'Reject the midpoint and VWAP, target the opposite initial-balance extreme',
          },
          {
            label: 'No-trade day',
            value: 'A trend day that never returns to the midpoint or VWAP is left alone',
          },
        ],
      },
      {
        title: '4. Trade Asia after the Tokyo open',
        body: 'Wait until 8:00 p.m. Eastern. Mark the high and low of the first two Asia hours. A sweep and rejection of that range is a fade. A breakout that holds flips the bias, and the trade is a retest of the broken edge, often with VWAP. She sets alerts at the range edges because the evening is busy. Targets are prior levels to the left, or a fixed 3R or 4R.',
        rows: [
          {
            label: 'Skip window',
            value: 'The first hours after the 6:00 p.m. open are treated as low volume',
          },
          {
            label: 'Fade',
            value: 'Sweep of the two-hour high or low, then an aggressive rejection',
          },
          {
            label: 'Continuation',
            value: 'Breakout, then a retest of the range edge and VWAP',
          },
        ],
      },
      {
        title: '5. Size to $200, lock the day, and stay out of poor conditions',
        body: 'Place the stop at a recent swing or beyond a level, then let the position tool compute the contract count for $200 of risk. Round the fractional micro size up or down. Work backward from drawdown: five red days on a $2,000 buffer is $400 a day, and two losses a day is $200 a trade. Set the platform daily loss limit to lock the account. Skip chop, early Asia, the first candle of an unconfirmed breakout, power hour, thin lunch or holiday volume, and CPI, PPI, FOMC, or NFP. Journal the plan, the trades, and the emotions every day.',
        rows: [
          {
            label: 'Spoken size example',
            value: '6.8 contracts for the $200 stop',
          },
          {
            label: 'On-screen gold tool',
            value: 'Later sketch shows quantity 6.897, stop PnL −$200, reward-to-risk 2.79',
          },
          {
            label: 'Daily stop',
            value: 'Two losses, then the account locks and the session is done',
          },
        ],
      },
    ],
    tradeExample: [
      {
        stage: 'Prep chart',
        action: 'Mark Friday’s high and low and the weekly and session profiles',
        example:
          'MNQ1! weekend prep uses Friday, Oct 2, 2026. The chart labels previous day high 31,284.50 and previous day low 30,761.50',
      },
      {
        stage: 'Session levels',
        action: 'Read the New York value area and the previous-week profile',
        example:
          'Oct 2 labels: value-area high 31,163.25, point of control 31,049.00, value-area low 31,004.50. Previous week: 30,865.25, 30,625.75, and 30,599.25',
      },
      {
        stage: 'Plan',
        action: 'Write if-then cases at the levels above and below',
        example:
          'A rejection at value-area high or a sweep of the previous day high is a short case. A wick under value-area low into the demand zone is a long case',
      },
      {
        stage: 'Initial balance',
        action: 'After 10:30, mark the first-hour high, low, and midpoint',
        example:
          'Chart dates shown: Sep 18, Sep 21, Sep 24, Sep 30, and Oct 1, 2026, all on MNQ1! 5-minute',
      },
      {
        stage: 'Continuation short',
        action: 'Sell a rejection of the midpoint and anchored VWAP, target the initial-balance low',
        example:
          'Thu 01 Oct ’26 drawing. Yahoo NQ=F later printed an 11:00 low of 30,529.25, then a 13:00 high of 30,883.50',
      },
      {
        stage: 'Continuation long',
        action: 'Buy a pullback to the midpoint and VWAP, target the initial-balance high',
        example:
          'Wed 30 Sep ’26 drawing. She calls the trade 3.5 risk to reward. The paused tool’s pixel span is about 8 to 1',
      },
      {
        stage: 'No trade',
        action: 'Leave a trend day that never returns to the midpoint or VWAP',
        example:
          'Mon 21 Sep ’26. Yahoo’s session low is 30,202.25 in the 9:00 hour, and the 15:00 hour high is 30,862.75',
      },
      {
        stage: 'Asia NQ',
        action: 'Mark the two-hour range, then judge the Tokyo break',
        example:
          'Thu 01 Oct ’26 replay. Price breaks above the range toward the 20:00 hour high of 30,920.00, then trades back inside. She says a long on the retest would have been a loss',
      },
      {
        stage: 'Asia gold',
        action: 'Short a VWAP retest after a downside break of the two-hour range',
        example:
          'MGC1!, Tue 29 Sep ’26, around 21:33. First tool: quantity 7.692, reward-to-risk 3.12, target 8.1 points, target PnL $623.10, stop PnL −$200',
      },
      {
        stage: 'Resize',
        action: 'Keep the $200 stop and let the tool change the quantity',
        example:
          'Later gold sketch: quantity 6.897, reward-to-risk 2.79, target still 8.1 points, target PnL $558.60, stop PnL −$200. The spoken 6.8 contracts sits next to this later quantity',
      },
      {
        stage: 'Outcome on the replay',
        action: 'Watch whether the gold sketch reaches the target and whether the range is reclaimed',
        example:
          'Later frames show the drop running through the green target zone, then a reclaim back through the range. She says the move missed the point of control. No personal fill ticket is shown',
      },
      {
        stage: 'Independent record',
        action: 'Compare the chart dates with Yahoo hourly bars',
        example:
          'GC=F on Sep 29: 21:00 low 4,198.6, then 22:00 high 4,216.0. NQ=F on Oct 1: 20:00 high 30,920.00, 21:00 low 30,791.50, then a recovery',
      },
    ],
    factChecks: [
      {
        claim: 'The strategy made $100,000 in 2 months',
        check:
          'The title says $100,000. The open says August payouts were $62,000 and September payouts were $42,000. Those two spoken months add to $104,000.',
        status: 'conflict',
      },
      {
        claim: 'August prop-firm payouts were $62,000',
        check:
          'The August payout table shows 20 PAID rows: five at $2,000 on Aug 23, five at $2,500 on Aug 13, five at $2,500 on Aug 10, and five at $2,000 on Aug 5. Those rows sum to $45,000. A September slide also shows two Aug 11 Rise payouts of $1,500. Adding those brings the on-screen August total to $48,000, still short of $62,000. On The Day Trading Show, published Oct 24, 2026, she said August payouts were about $62,000.',
        status: 'conflict',
      },
      {
        claim: 'September prop-firm payouts were $42,000',
        check:
          'One September table shows a $2,000 payout requested Sep 23 and approved Sep 24, five $2,400 payouts on Sep 10, and five $2,000 payouts on Sep 7. Those rows sum to $24,000. A Rise slide shows Sep 21 payouts of four times $2,500 plus one $3,000, which sum to $13,000. Distinct September rows on screen sum to $37,000. Two days earlier she told the podcast September was about $40,000. The video says $42,000.',
        status: 'conflict',
      },
      {
        claim: 'Lucid certificates document the payout months',
        check:
          'The video shows a Lucid Trading certificate to Krista dated August 14, 2026, for $12,500, funded. That amount matches the five Aug 13 rows of $2,500. A second certificate dated September 8, 2026, shows $10,000 and matches the five Sep 7 rows of $2,000. The certificates are screenshots in the video. They support those two batches. They do not total the spoken monthly figures.',
        status: 'partial',
      },
      {
        claim: 'The best setup wins about 70% of the time',
        check:
          'The 70% figure is spoken in the open. The video shows no trade count, no journal export, and no win-rate table.',
        status: 'self-reported',
      },
      {
        claim: 'The Oct 2 prep chart marks the previous day high and low',
        check:
          'The chart labels previous day high 31,284.50 and previous day low 30,761.50. Yahoo NQ=F on Oct 2, 2026 printed a high of 31,282.50 and a low of 30,760.25. The chart is 2.00 points above the Yahoo high and 1.25 points above the Yahoo low. MNQ1! and the continuous NQ print can differ by a small amount. The labels are close to the independent session extremes.',
        status: 'partial',
      },
      {
        claim: 'The Sep 30 initial-balance long is a 3.5 risk-to-reward trade',
        check:
          'On the paused Wed 30 Sep ’26 frame, the yellow entry sits about 132 pixels under the initial-balance high and about 16 pixels over the bottom of the red stop. That drawing is about 8 to 1. The price axis on that frame is hidden, so the check is a pixel reading of the tool. Yahoo’s Sep 30 high is 30,906.00, printed in the 11:00 hour, after the 10:30 initial-balance window. A long toward the first-hour high could have been reached if that high sat at or under 30,906. The 3.5 figure is not what the paused drawing shows.',
        status: 'conflict',
      },
      {
        claim: 'The $200 risk example uses 6.8 contracts',
        check:
          'The risk chapter says the tool would call for 6.8 contracts. The gold sketch on screen first shows quantity 7.692 and reward-to-risk 3.12, with a $200 stop and an 8.1-point target worth $623.10. A later sketch of the same short shows quantity 6.897, reward-to-risk 2.79, and target PnL $558.60, still with a −$200 stop. The spoken 6.8 is close to 6.897, and she says the fractional size can be rounded. MGC is $10 per point: 8.1 × 6.897 × $10 is $558.66, and 8.1 × 7.692 × $10 is $623.05.',
        status: 'partial',
      },
      {
        claim: 'A $50,000 account with $2,000 of drawdown implies $200 risk per trade',
        check:
          'Five red days into a $2,000 buffer is $400 a day. Two losses a day is $200 a trade. The arithmetic matches her worked example. Firm drawdown rules differ, and the video uses this as a planning example.',
        status: 'confirmed',
      },
      {
        claim: 'The Oct 1 Asia replay breaks out and then fails',
        check:
          'The MNQ1! replay is stamped Thu 01 Oct ’26 around 20:15. Price labels near the pullback read 30,852.00 and 30,840.00. Yahoo NQ=F for that 20:00 hour printed a high of 30,920.00, a low of 30,810.00, and a close of 30,844.75. The 18:00 hour low was 30,760.25. Later frames show price back inside the range and chopping around VWAP. She says a long on the retest would have been a loss. Yahoo’s 21:00 hour low was 30,791.50, then prices recovered overnight. The spike and the return are on the independent hourly bars. The loss itself is her hypothetical, with no stop price on the checked frames.',
        status: 'partial',
      },
      {
        claim: 'The Sep 29 gold short could have paid about 3R, then the range was reclaimed',
        check:
          'The gold chart is MGC1! on Tue 29 Sep ’26. After 21:00 the replay breaks below the two-hour range, and the short tool is drawn on the VWAP retest. Later frames show the drop running through the green target and a later reclaim. Yahoo GC=F printed a 21:00 low of 4,198.6 and a 22:00 high of 4,216.0, so the hour after the break did trade lower and then bounced. The gold price axis on the checked frames is not readable, so the 8.1-point target and the point-of-control miss stay chart claims.',
        status: 'partial',
      },
      {
        claim: 'The video shows real trades, wins and losses',
        check:
          'The open promises real trades, wins and losses. The initial-balance examples are drawings on past sessions. The Asia examples are replay sketches, and she describes the NQ long as a trade she would have taken. Frames from the risk chapter through the close show the gold tool, the stay-out rules, and a talking chart. No personal entry ticket, account fill, or closed win-loss blotter appears.',
        status: 'partial',
      },
      {
        claim: 'The description’s 15-minute opening-range tag is the setup taught here',
        check:
          'The description hashtags include a 15-minute opening-range strategy. The lesson defines the initial balance as the first 60 minutes and compares the Asia breakout with a 15-minute opening-range idea. The New York rules in this video use the 60-minute range.',
        status: 'partial',
      },
    ],
    marketTable: [
      {
        item: 'Oct 2 previous day',
        video: 'Chart previous day high 31,284.50, previous day low 30,761.50',
        record: 'Yahoo NQ=F, Oct 2, 2026: high 31,282.50, low 30,760.25, close 31,061.75',
      },
      {
        item: 'Oct 2 session profile',
        video: 'Value-area high 31,163.25, point of control 31,049.00, value-area low 31,004.50',
        record: 'These are chart labels. Yahoo hourly bars do not rebuild a volume profile',
      },
      {
        item: 'Previous week profile',
        video: 'Value-area high 30,865.25, point of control 30,625.75, value-area low 30,599.25',
        record: 'Yahoo NQ=F from Sep 27 18:00 to Oct 2 16:00: high 31,282.50, low 30,356.75',
      },
      {
        item: 'Sep 21 no-trade day',
        video: 'Bullish day that never retested the midpoint or VWAP',
        record: 'Yahoo NQ=F: 9:00 low 30,202.25, 15:00 high 30,862.75',
      },
      {
        item: 'Oct 1 continuation short',
        video: 'Reject the midpoint, target the initial-balance low, on the Oct 1 chart',
        record: 'Yahoo: 10:00 low 30,560.75, 11:00 low 30,529.25, 13:00 high 30,883.50',
      },
      {
        item: 'Oct 1 Asia spike',
        video: 'Breakout above the two-hour range, then a pullback',
        record: 'Yahoo 20:00 hour: high 30,920.00, low 30,810.00, close 30,844.75',
      },
      {
        item: 'Sep 29 gold Asia',
        video: 'Downside break after the Tokyo open, short on the VWAP retest',
        record: 'Yahoo GC=F: 21:00 low 4,198.6, close 4,203.6; 22:00 high 4,216.0',
      },
      {
        item: 'Gold risk tool',
        video: 'Quantity 6.897, reward-to-risk 2.79, target PnL $558.60, stop −$200',
        record: '8.1 points × 6.897 × $10 = $558.66. The $200 stop implies about 2.9 points',
      },
      {
        item: 'August payout table',
        video: 'Spoken August payouts $62,000',
        record: 'Twenty PAID rows on the August slide sum to $45,000',
      },
      {
        item: 'September payout slides',
        video: 'Spoken September payouts $42,000',
        record: 'September-dated rows on the two slides sum to $37,000',
      },
    ],
    risks: [
      'The payout slides are gross prop payouts. On the Oct 24 podcast she said August and September evaluation fees were about $3,000 to $4,000 each, and that she was copy-trading five accounts and blowing them.',
      'The chart examples are chosen after the session is known. A clean midpoint rejection on a replay does not measure how often the same drawing fails live.',
      '“Reaction,” “aggressive,” and “confirmation” leave discretion. Two traders can mark a different swing and take a different trade at the same level.',
      'The gold tool uses fractional micro quantity. Rounding 6.897 up or down changes the dollar risk away from exactly $200.',
      'A $200 stop can fill worse than planned. News, the open, and a thin Asia book can gap through the swing used as the stop.',
      'MNQ is $2 per point and MGC is $10 per point. The same point stop is a different dollar risk on the full-size contracts she names, NQ and gold.',
      'Copy-trading several prop accounts multiplies both the payout and the evaluation loss. A daily lock on one account does not by itself stop the next evaluation purchase.',
      'The 70% win-rate line has no sample on screen. A high win rate with a small reward, or a low win rate with a large reward, can still lose after fees.',
      'Initial-balance mid and VWAP can sit apart. Treating them as one zone adds a second discretionary choice.',
      'Asia’s first move can reverse through the range, which is what she says happened on the NQ retest example. A breakout bias can still lose.',
      'Affiliate links for Edgeful, Tradezella, and several prop firms sit under the lesson. The certificates and tables are the trader’s own screenshots.',
    ],
    gaps: [
      {
        gap: 'A personal fill blotter',
        why: 'The open promises real wins and losses. The checked frames show drawings and hypothetical Asia trades, then the rules.',
      },
      {
        gap: 'Exact initial-balance prices',
        why: 'Several 5-minute example frames hide or dim the price axis, so the drawn entry, stop, and target cannot be read as ticks.',
      },
      {
        gap: 'Asia range prices',
        why: 'The Oct 1 dashed range high and low were not cleanly readable on the price scale. The 20:00 spike is confirmed from Yahoo, and the drawn edges are not.',
      },
      {
        gap: 'Volume-profile rebuild',
        why: 'The value-area labels are taken from the chart. Public hourly bars do not reproduce the profile calculation.',
      },
      {
        gap: 'The missing payout rows',
        why: 'August and September screens sum short of the spoken monthly totals. Other firms or dates may exist off the slides.',
      },
      {
        gap: 'Net result after evaluation fees',
        why: 'The video quotes payouts. It does not subtract the evaluation spend she described on the podcast.',
      },
      {
        gap: 'The 70% sample',
        why: 'No date range, trade count, or setup definition accompanies the win-rate claim.',
      },
    ],
    notes: [
      'Views, likes, comments, and the 56.1K subscriber count were read from the YouTube page on Dec 25, 2026. The page showed 1,485,339 views, 21,579 likes, and 833 comments. The player title and video id matched the watch URL.',
      'Chapter titles follow the video’s chapter list. Payout rows, Lucid certificates, level labels, initial-balance dates, Asia replay stamps, and the gold position-tool labels were checked on HD frames.',
      'Independent checks use Yahoo NQ=F and GC=F hourly and daily bars, and the Oct 24, 2026 Day Trading Show episode with Krista. Podcast figures are her statements, not broker records.',
      'Yahoo 5-minute and 15-minute history for late September 2026 was outside the 60-day window on the check date, so those examples are compared with hourly bars.',
      'This workbook page is analysis of a public video, not investment advice.',
    ],
  },
  {
    id: 'KHEQ5g55dQ4',
    title:
      'STEAL The 1-Minute Strategy That Made Him $1.8M+ (Works EVERY Session)',
    url: 'https://www.youtube.com/watch?v=KHEQ5g55dQ4',
    channel: 'Chart Fanatics',
    published: 'Oct 4, 2026',
    duration: '1:42:24',
    views: '894,732',
    likes: '10,214',
    comments: '670',
    status: 'ready',
    summary:
      'Chart Fanatics interview with JJ Simon, hosted by Words of Rizdom. He teaches a 1-minute NASDAQ futures process he calls Fair Pricing Theory, then trades funded accounts on Tuesday, Aug 25, 2026, and reviews Friday, Aug 28. The title and description use $1.8 million in prop payouts. In the conversation he says about $1.5 million, about $400,000 spent, and about $250,000 still available to withdraw.',
    verdict:
      'A detailed prop-firm playbook: session fair price, continuation and reversion, and dollar targets taken from the account rules. The payout totals, account count, and live-day profit are his statements. Checked frames show order tickets and account panels, and those tickets use dollar targets other than the spoken $3,210.',
    stats: [
      { label: 'Title payout claim', value: '$1.8M+' },
      { label: 'Spoken payouts in the interview', value: 'about $1.5M' },
      { label: 'Spoken evaluation cost', value: 'about $400,000' },
      { label: 'Eval template', value: '25-point stop, 38-point target' },
      { label: 'Live ticket at 1:17', value: '2 NQ, $3,000 / $2,490' },
      { label: 'Friday short on screen', value: '6 contracts from 29,678.25' },
    ],
    chapters: [
      {
        time: '0:00',
        title: 'Intro',
        detail: 'Host frames the $1.5 million and $1.8 million payout claims',
      },
      {
        time: '2:11',
        title: 'How JJ Built His Trading Strategy',
        detail: 'Fair price, 9:30 open, continuation, then reversion',
      },
      {
        time: '5:52',
        title: 'Why He Trades The 1-Minute Chart',
        detail: 'Displacement and break of structure on the 1-minute chart',
      },
      {
        time: '7:55',
        title: 'How Prop Firm Rules Change The Strategy',
        detail: 'Target first, then the stop that fits the account',
      },
      {
        time: '10:49',
        title: 'Trading Accounts With Consistency Rules',
        detail: 'He says evaluations have a 50% consistency rule',
      },
      {
        time: '15:58',
        title: 'How JJ Sets His Take Profits',
        detail: 'Funded targets follow the points available toward fair price',
      },
      {
        time: '18:54',
        title: 'Building A Mechanical Trading System',
        detail: 'Expected value, pass rate, and a $100 evaluation example',
      },
      {
        time: '26:19',
        title: 'The Limitations Of His Prop Firm Model',
        detail: 'Static risk is built for the prop account',
      },
      {
        time: '28:35',
        title: 'Can This Strategy Work On A Live Account?',
        detail: 'He says the static targets are prop-specific',
      },
      {
        time: '30:36',
        title: 'The Biggest Mistakes Traders Make',
        detail: 'Changing fair price after losing reversion trades',
      },
      {
        time: '33:29',
        title: 'Discipline, Overtrading & The 3-Loss Rule',
        detail: 'Three losses in a row ends the session; layer accounts',
      },
      {
        time: '43:00',
        title: 'How He Trades Different Consistency Rules',
        detail: 'Keep consistency accounts near 1:1 or 1:1.5',
      },
      {
        time: '45:19',
        title: 'Is There A Limit To Scaling Prop Firms?',
        detail: 'About $1.5 million in under 18 months; live-account caps',
      },
      {
        time: '48:22',
        title: 'The Cost Behind $1.8M+ In Payouts',
        detail: 'About $400,000 spent; monthly path from $17,000',
      },
      {
        time: '52:02',
        title: 'Mechanical vs Discretionary Trading',
        detail: 'CPI and PPI chart walkthroughs on the 1-minute replay',
      },
      {
        time: '1:12:52',
        title: 'How JJ Handles Losing Sessions',
        detail: 'Losses stay inside the evaluation fee if the account is gone',
      },
      {
        time: '1:14:05',
        title: 'How Much Money Do You Need To Start?',
        detail: 'Started with about $5,000; pass rate times payout rate',
      },
      {
        time: '1:17:05',
        title: 'Live Trading',
        detail: 'Tuesday, Aug 25 funded session, then Friday, Aug 28',
      },
      {
        time: '1:37:19',
        title: 'Reviewing The Rest Of The Week',
        detail: 'Wednesday and Thursday recaps on the chart',
      },
      {
        time: '1:40:33',
        title: 'Final Takeaways',
        detail: 'Know the account numbers and the prop-firm targets',
      },
    ],
    overview: [
      'The guest is JJ Simon. The host is Words of Rizdom. The channel is Chart Fanatics. The video runs 1 hour, 42 minutes, and 24 seconds, and it was published Oct 4, 2026.',
      'He trades NASDAQ futures on the 1-minute chart. Fair price starts as the 9:30 a.m. Eastern open. The first trade of a session is a continuation in the direction of the opening candle when that candle breaks prior structure. Later trades try to revert toward fair price.',
      'On a scheduled 8:30 a.m. news day, he treats the pre-news price as fair. If the cash open returns to that pre-news price, he drops the 9:30 print as the target. Unexpected news, such as a tweet, moves fair price to the consolidation after the news.',
      'Evaluation trades use a static 25-point stop and 38-point target. One NQ contract is $20 per point, so that template is −$500 and +$760. If the opening candle is larger than 25 points, he halves the contracts and uses 50 and 76.',
      'Funded targets come from the account. He looks at points available toward fair price and picks a dollar target the account still needs. Common stops he names are 25, 37.5, 50, and 75 points. He waits for the candle close.',
      'He says he trades the first 90 minutes of New York, Asia, and New York afternoon, and that London also works. After 11:00 a.m., 9:30 is a higher-timeframe bias. From 11:00 to 2:00 p.m. he calls the market thin. At 2:00 p.m. he may trade back toward 9:30 if the afternoon opens away from it.',
      'Three losses in a row end that session. He says he runs about 45 accounts, layers entries across accounts, and uses Tradovate tabs. If he feels tilted, he says to trade evaluations rather than a funded account that is close to a payout.',
      'The live section is Tuesday, Aug 25, 2026. He resets fair price to the consolidation before the open. He says a continuation long made $1,200 and was not recorded, two reversion shorts made about $3,200 and $1,500, and two later longs lost about $2,000. Friday, Aug 28 is the second live day. Wednesday and Thursday are chart recaps.',
      'The description links Chart Academy, an Apex discount code, NinjaTrader, Deepcharts, TradeZella, propfirmtrader.com, and a Chart Fanatics playbook. Those links sit beside the strategy lesson.',
    ],
    strategyDefinition:
      'Fair Pricing Theory on the 1-minute NASDAQ futures chart. Mark a fair price: the 9:30 a.m. Eastern open on an ordinary day, or the pre-news price when scheduled news has already moved the market. Take one continuation in the direction of the opening candle if it breaks structure. Then take displacement or break-of-structure entries back toward fair price. On an evaluation, keep the dollar risk static, with 25 points and 38 points as the default. On a funded account, set the target from the dollars that account still needs, and place the stop from that account’s risk. Stop the session after three losses in a row.',
    strategySteps: [
      {
        title: 'Mark fair price',
        body: 'Before the session, mark the 9:30 open. Higher-timeframe bias is the reverse of the prior 6 to 12 hours. On a scheduled news day, the pre-news price can replace the open once the cash session trades back to it.',
        rows: [
          { label: 'Ordinary fair price', value: '9:30 a.m. ET open' },
          { label: 'Scheduled news', value: 'Pre-news price, often the 8:30 print' },
          { label: 'Unexpected news', value: 'Consolidation after the move' },
          { label: 'After 11:00 a.m.', value: '9:30 is a bias, not the target' },
        ],
      },
      {
        title: 'Take the opening continuation',
        body: 'The first trade follows the color of the opening candle when that candle breaks prior structure. The default evaluation bracket is a 25-point stop and a 38-point target. A wide opening candle uses half the contracts and a 50-point stop with a 76-point target.',
        rows: [
          { label: 'Default stop', value: '25 points' },
          { label: 'Default target', value: '38 points' },
          { label: 'One NQ contract', value: '−$500 / +$760' },
          { label: 'Wide open', value: 'Half size, 50 / 76' },
        ],
      },
      {
        title: 'Enter the reversion',
        body: 'A displacement needs a body larger than the previous candle and a close beyond the previous wick. Later in the PPI walkthrough he adds that the displacement has to displace a candle of the opposite color. A break of structure is a wick beyond its two neighbors, then a close through that wick. Wait for the close.',
        rows: [
          { label: 'Displacement', value: 'Larger body and a close beyond the prior wick' },
          { label: 'Opposite color', value: 'Added during the PPI example' },
          { label: 'Structure', value: 'Wick beyond the two neighboring candles' },
          { label: 'Trigger', value: 'Candle close' },
        ],
      },
      {
        title: 'Set the funded target from the account',
        body: 'He chooses the take profit first. The target has to sit close to fair price. He says he wants about 80% of the planned points already available toward fair price, or about 75% if he is being greedy. The stop is then the dollar risk that account allows. He calls the stop secondary.',
        rows: [
          { label: 'Target source', value: 'Dollars the account still needs' },
          { label: 'Minimum room', value: 'About 80% of the planned move' },
          { label: 'Common stops', value: '25, 37.5, 50, and 75 points' },
          { label: 'Target steps', value: 'Often 25-point increments' },
        ],
      },
      {
        title: 'Fit the prop rules',
        body: 'He uses about 1:1.5 on evaluations because a $3,000 target against a $2,000 max loss is 1.5. Consistency accounts stay near 1:1 or 1:1.5. He says a 1:4 target fights a consistency rule. Accounts without that rule can use larger targets when fair price is far away.',
        rows: [
          { label: 'Eval example', value: '$3,000 target, $2,000 max loss' },
          { label: 'Eval fee example', value: '$100' },
          { label: 'Pass cost', value: 'Fee divided by pass rate' },
          { label: 'His 25% example', value: '$100 / 0.25 = $400' },
        ],
      },
      {
        title: 'Stop the session',
        body: 'Three losses in a row means the market is not reverting to his fair price, and he stops that session. He layers new accounts on later signals instead of copying every trade. The three-loss rule is per session.',
        rows: [
          { label: 'Loss stop', value: 'Three losses in a row' },
          { label: 'Accounts', value: 'About 45, his figure' },
          { label: 'Execution', value: 'Tradovate tabs, one account per trade' },
          { label: 'Tilt rule', value: 'Trade evaluations, protect a funded payout' },
        ],
      },
    ],
    tradeExample: [
      {
        stage: 'CPI replay',
        action: 'Mark the July 14 news spike and the later reversion',
        example:
          'NQ1! 1-minute, Tue 14 Jul ’26, 08:37 candle: open 29,848.75, high 29,857.75, low 29,819.25, close 29,820.25. A short tool on that frame shows a 65-point stop, quantity 0.192, and reward-to-risk 2.55',
      },
      {
        stage: 'CPI structure short',
        action: 'Short the break back toward the pre-news area and hold a funded target past fair price',
        example:
          'Replay near 09:35: the candle low is 29,685.00. The closed tool shows target 175.25 points, stop 58.75 points, quantity 0.213, and reward-to-risk 2.98. He says the dashboard target closest to the move was 175 points',
      },
      {
        stage: 'CPI afternoon',
        action: 'Keep the pre-news line as fair price after the cash open returns to it',
        example:
          'Later July 14 frames show price back near the blue line around 10:10 and again near 10:36. He says he took three entries that morning and that the 9:30 print was the wrong fair price once the open returned to the pre-news area',
      },
      {
        stage: 'PPI teaser',
        action: 'Use the early chart as a July 15 example, separate from the 25/38 template',
        example:
          'Wed 15 Jul ’26, 10:09 candle close 29,823.50. The position tool shows target 39.50 points, quantity 0.154, reward-to-risk 0.49, and stop 81.25 points',
      },
      {
        stage: 'PPI walkthrough',
        action: 'Revert toward the pre-news price and skip candles that fail the displacement rule',
        example:
          'He rejects candles that do not close beyond the prior wick, and he skips a same-color candle that does not displace the opposite color. He says one 38/25 evaluation short was stopped just before the target',
      },
      {
        stage: 'Tuesday ticket',
        action: 'Open the funded short ticket before the live reversion',
        example:
          'NQ1! on Tue 25 Aug ’26. Sell quote 29,398.00, buy 29,398.75. Order ticket: sell 2 F.US.ENQU26 at market, take profit $3,000.00 and 300 ticks, stop $2,490.00 and 249 ticks, tick value $10.00',
      },
      {
        stage: 'Tuesday dashboard target',
        action: 'Replace the ticket target with the dollars the account still needs',
        example:
          'He says the account wants $3,210, and a second account wants $1,500, which he sets as $1,505. A later frame shows a working order labeled quantity 2 and +$2,960.00 beside price 29,306.50',
      },
      {
        stage: 'Tuesday path',
        action: 'Watch the short trade down through the morning range',
        example:
          'At 09:56 the candle close is 29,306.75. A chart tool shows open PnL 59.00 points, quantity 0.481, and reward-to-risk 3.88. At the 10:00 hour the candle close is 29,231.75, and a toast reads Sell 2 at 29,169.25',
      },
      {
        stage: 'Tuesday result',
        action: 'Record his spoken day separately from the tickets',
        example:
          'He says the unrecorded continuation won $1,200, the reversions won about $3,200 and $1,500, and two long attempts lost about $2,000. He calls the day net up. The checked frames do not show a closed blotter for those four results',
      },
      {
        stage: 'Friday accounts',
        action: 'Read the Aug 28 account panel during the second live day',
        example:
          'Chart stamp 08/28/2026. Last price 29,595.50, position mark 29,594.00, quantity field 2. Visible day PnL includes +$1,511.28, +$995.64, +$991.28, +$5.64, $0.00, and −$1,038.72',
      },
      {
        stage: 'Friday six-lot short',
        action: 'Short six contracts for a $6,000 account target',
        example:
          'Position −6 at 29,678.25, last 29,648.25, open PnL +$3,540.00. Two account rows show net liquidation about $156,492.72 and $153,588.68. He says six contracts and 50 points make the $6,000 target',
      },
      {
        stage: 'Wednesday recap',
        action: 'Review the Aug 26 open as a reversion day',
        example:
          'Wed 26 Aug ’26, 09:55 candle close 29,316.25. The chart shows the cash-session rally off the morning low. He says the opening second was green and the trades reverted toward the pre-news price',
      },
      {
        stage: 'Independent record',
        action: 'Compare the chart dates with Yahoo NQ=F hourly bars',
        example:
          'July 14 09:00 low 29,685.00 matches the CPI replay low. Aug 25 10:00 hour low 29,138.00 and close 29,232.50 sit with the live selloff. Aug 26 09:00 hour high 29,332.75 and low 29,133.50 sit with the Wednesday rally',
      },
    ],
    factChecks: [
      {
        claim: 'The strategy made $1.8 million or more in prop payouts',
        check:
          'The title and description say $1.8 million or more, and the host intro says over $1.8 million. In the same video JJ says over $1.5 million, then about $1.5 million in under 18 months. His July 25, 2026 video says $1.6 million. His Sep 22, 2026 video says $1,931,000 in payouts after the split. The frames checked in this episode show no payout table, bank record, or tax form.',
        status: 'conflict',
      },
      {
        claim: 'The payouts cost about $400,000',
        check:
          'He says the cost so far is about $400,000, that he started with about $5,000, and that stopping and withdrawing could return about $250,000 more. He then says $400,000 spent and $1.75 million in profit. On Sep 22, 2026 he said he spent $550,000 on evaluations. Both figures are his statements.',
        status: 'conflict',
      },
      {
        claim: 'The monthly path was $17,000, then $20,000, $40,000, $60,000, $80,000, and $100,000',
        check:
          'That sequence is spoken in the open and again in the cost chapter. Later he says recent months were about $100,000, then $75,000, then $60,000, then $100,000. On Sep 22, 2026 he said the first correct month was February 2025 with $17,000, then about $40,000 and $46,000, and May about $83,000. No monthly statement appears in this episode.',
        status: 'self-reported',
      },
      {
        claim: 'Buying an evaluation has a 91% chance of returning nothing',
        check:
          'He multiplies a pass rate of about 33% or 30% by a payout rate. The transcript renders the product as 0.09%. The same answer says a 91% chance of nothing and that nine times out of ten the $100 evaluation is lost. Those two lines describe about a 9% chance of a payout. His $100 fee and 25% pass-rate example, $400 per pass, is consistent arithmetic.',
        status: 'partial',
      },
      {
        claim: 'Evaluations have a 50% consistency rule',
        check:
          'He says evaluations have a 50% consistency rule and that he therefore keeps evaluation targets near 1:1.5. Topstep’s 50K Trading Combine page, checked for this workbook, lists a consistency target of 55%, a $3,000 profit target, and a $2,000 maximum loss. Apex 50K plan summaries list no evaluation consistency rule and a 50% funded consistency rule. The 50% line does not describe every evaluation.',
        status: 'conflict',
      },
      {
        claim: 'A 50K evaluation has a $3,000 target and a $2,000 max loss',
        check:
          'Topstep’s 50K Combine lists a $3,000 target and a $2,000 maximum loss. Apex 50K summaries list the same two figures. The ratio is 1.5. His 38-point target over a 25-point stop is 1.52. The $100 evaluation fee is his example. Topstep’s listed 50K Combine price is $49 a month plus a $149 activation fee, and Apex list prices vary by plan and discount.',
        status: 'partial',
      },
      {
        claim: 'One NQ contract at 25 and 38 points is −$500 and +$760',
        check:
          'NQ is $20 per point. 25 × $20 = $500, and 38 × $20 = $760. Six contracts times 50 points times $20 = $6,000, which matches his Friday explanation of the $6,000 target. Two contracts times 300 ticks, with a $10 combined tick value, equals the $3,000 take profit on the Tuesday ticket.',
        status: 'confirmed',
      },
      {
        claim: 'The July 14 CPI short ran about 175 points back toward fair price',
        check:
          'BLS lists the June CPI release for Tuesday, July 14, 2026, at 8:30 a.m. Eastern. The replay is stamped Tue 14 Jul ’26. The 09:35 candle low on the chart is 29,685.00, and Yahoo NQ=F for that 09:00 hour also printed a low of 29,685.00. The closed tool shows 175.25 points. Yahoo’s 08:00 hour high was 29,921.75, so the news hour did spike. The 175-point tool is a chart drawing with quantity 0.213.',
        status: 'partial',
      },
      {
        claim: 'July 15 was a PPI reversion day',
        check:
          'BLS lists the June PPI release for Wednesday, July 15, 2026, at 8:30 a.m. Eastern. The early teaser chart is stamped Wed 15 Jul ’26 at 10:09, and its close of 29,823.50 matches the Yahoo 10:00 hour open. Yahoo’s July 15 high was 30,062.50 and the low was 29,397.00. The 10:00 hour low was 29,536.75. The session sold off after the morning high. The exact 1-minute entry path is the replay, and 1-minute history was outside the public window used here.',
        status: 'partial',
      },
      {
        claim: 'The Tuesday live shorts hit the $3,210 and $1,505 targets',
        check:
          'He says both funded shorts hit. The ticket on screen before the trade shows a $3,000 take profit and a $2,490 stop on 2 contracts. After he checks the dashboard, he says the target is $3,210 and the second account is $1,505. A later frame shows a working order of quantity 2 and +$2,960.00 at 29,306.50, and a toast that reads Sell 2 at 29,169.25. Yahoo NQ=F on Aug 25 printed a 10:00 hour low of 29,138.00, so a short from the 29,398 area had room to travel. The spoken fills are his narration.',
        status: 'partial',
      },
      {
        claim: 'Tuesday finished up about $5,700 after the losses',
        check:
          'He says the continuation won $1,200, the reversions won $3,200 and $1,500, and the two long attempts lost about $2,000. He then says “minus 2K plus 5.7 or something” and that the day was net up. $1,200 + $3,200 + $1,500 = $5,900, and $5,900 − $2,000 = $3,900. The $5,700 figure is close to the gross wins. No closed daily statement is on the checked frames. He also says the $1,200 continuation was not recorded.',
        status: 'conflict',
      },
      {
        claim: 'Friday finished four for four and up $9,000',
        check:
          'He says three smaller accounts were aiming for $1,000 and one larger account for $6,000, then says four for four and up $9,000, then four for five. Three times $1,000 plus $6,000 is $9,000. The Aug 28 panel shows several day PnL figures, including about +$1,511, about +$996, about +$991, and −$1,038.72. A later frame shows a short of 6 contracts from 29,678.25 with open PnL +$3,540. Yahoo’s Aug 28 09:00 hour low was 29,562.75 and the 10:00 hour high was 29,799.00. The $9,000 close is his summary.',
        status: 'partial',
      },
      {
        claim: 'The live chart times are Pacific',
        check:
          'He says he is on Pacific time and that 7:00 a.m. his time is 10:00 a.m. Eastern. Friday frames show the cash-open drop on an axis labeled around 6:30, and last prices near 29,595 and 29,648 fit Yahoo’s Aug 28 09:00 Eastern hour. One platform clock on those frames reads 6:39:20 AM CDT and another reads 6:31:40 AM CDT. The axis behavior matches the session he describes, and the clock label says Central.',
        status: 'partial',
      },
      {
        claim: 'The description’s verified $1.8 million is shown in the episode',
        check:
          'The description says verified $1.8+ million in prop firm payouts. The cost chapter frame checked here is a talking-head shot. Live frames show TradingView and platform tickets, plus account rows named with a LAUNCHJACOB prefix. Those panels show day PnL and net liquidation. They do not total $1.5 million or $1.8 million.',
        status: 'self-reported',
      },
    ],
    marketTable: [
      {
        item: 'July 14 CPI hour',
        video: 'Replay stamped Tue 14 Jul ’26, news spike, then a short',
        record: 'Yahoo NQ=F 08:00 hour: high 29,921.75, low 29,570.00, close 29,772.50',
      },
      {
        item: 'July 14 09:35 low',
        video: 'Chart candle low 29,685.00 during the CPI replay',
        record: 'Yahoo NQ=F 09:00 hour low 29,685.00, close 29,781.25',
      },
      {
        item: 'July 14 later low',
        video: 'Price trades back through the blue fair-price line',
        record: 'Yahoo NQ=F 10:00 hour low 29,567.50, close 29,772.50',
      },
      {
        item: 'July 15 PPI session',
        video: 'Wed 15 Jul ’26 teaser close 29,823.50 at 10:09',
        record: 'Yahoo 10:00 hour open 29,823.50, low 29,536.75; day high 30,062.50, low 29,397.00',
      },
      {
        item: 'Aug 25 live short',
        video: 'Ticket sell quote 29,398.00; later close 29,231.75',
        record: 'Yahoo 09:00 hour high 29,414.75, close 29,312.75; 10:00 hour low 29,138.00, close 29,232.50',
      },
      {
        item: 'Aug 25 daily range',
        video: 'Funded shorts toward the pre-open consolidation, then long attempts',
        record: 'Yahoo NQ=F Aug 25: high 29,425.75, low 29,017.00, close 29,276.75',
      },
      {
        item: 'Aug 26 recap',
        video: 'Wednesday chart, 09:55 close 29,316.25, rally after the open',
        record: 'Yahoo 09:00 hour: open 29,151.75, high 29,332.75, low 29,133.50, close 29,331.25',
      },
      {
        item: 'Aug 28 Friday',
        video: 'Last 29,595.50 with a 2-lot mark; later short 6 from 29,678.25',
        record: 'Yahoo 09:00 low 29,562.75; 10:00 high 29,799.00; 11:00 low 29,544.25',
      },
      {
        item: 'Tuesday ticket math',
        video: '2 contracts, take profit $3,000 and 300 ticks, stop $2,490 and 249 ticks',
        record: '300 ticks = 75 points. 75 × 2 × $20 = $3,000. 249 ticks = 62.25 points. 62.25 × 2 × $20 = $2,490',
      },
      {
        item: 'Friday six-lot math',
        video: 'Six contracts, 50 points, $6,000 target; open PnL +$3,540 at last 29,648.25',
        record: '6 × 50 × $20 = $6,000. From 29,678.25 to 29,648.25 is 30 points. 30 × 6 × $20 = $3,600',
      },
    ],
    risks: [
      'The payout totals are gross figures he states. Evaluation fees, resets, activation fees, and the profit split sit outside the title number. His own later video uses a $550,000 cost and a $1.931 million payout figure.',
      'A 91% chance of getting nothing means most evaluation fees are lost. His worked example still needs a payout large enough to cover the failed attempts.',
      'Static 25/38 risk is built around a $3,000 target and a $2,000 max loss. A live account, or a firm with a different consistency rule, changes the dollar result of the same 1-minute signal.',
      'He says the stop is secondary to the target. A stop chosen from account dollars can sit inside ordinary 1-minute noise, and price can hit that stop while the fair-price idea is still open.',
      'Layering many accounts multiplies both the winning day and the losing day. The Friday panel already shows one account down $1,038.72 while other rows are green.',
      'The live entries he describes include an early short, a half displacement, and a mid-candle long. Those choices are wider than the written close-and-displacement rule.',
      'News hours gap. The July 14 and July 15 sessions moved hundreds of points. A 25-point stop can fill beyond the planned $500.',
      'Fair price is revised during the session: the open, the pre-news price, a tweet consolidation, or the latest losing area. Two traders can mark a different fair price on the same chart.',
      'The Tuesday ticket, the spoken $3,210 target, and the later +$2,960 order label are three different profit figures for the same live idea.',
      'Fractional quantities on the replay tools, such as 0.213 and 0.481, are chart drawings. They are a different object from the 2-contract and 6-contract platform positions.',
      'Affiliate links for Apex, NinjaTrader, TradeZella, and prop-firm deal pages sit under the lesson. The account panels are the trader’s own platform screens.',
      'He says a random entry is about break-even before costs. Spread, commission, and the evaluation fee still make undisciplined clicking expensive.',
    ],
    gaps: [
      {
        gap: 'A payout ledger for this episode',
        why: 'The title uses $1.8 million. The checked cost-chapter frame is a talking head, and the live panels show day PnL rather than lifetime payouts.',
      },
      {
        gap: 'The $3,210 fill',
        why: 'He says the first funded short hit $3,210. The ticket shows $3,000, and a later order label shows +$2,960.00.',
      },
      {
        gap: 'The unrecorded $1,200 continuation',
        why: 'He says the opening continuation won $1,200 and that he forgot to record it.',
      },
      {
        gap: 'A closed Tuesday blotter',
        why: 'The day summary is spoken. The frames show a ticket, a working order, and a sell toast.',
      },
      {
        gap: 'Friday’s closed $9,000',
        why: 'The account panel changes during the session. The $9,000 line is his ending summary, including a later revision to four for five.',
      },
      {
        gap: 'One-minute independent bars',
        why: 'Yahoo 1-minute history for July and August 2026 was outside the 60-day window on Dec 25, 2026, so the checks use hourly bars.',
      },
      {
        gap: 'The pass-rate sample',
        why: 'The 33% pass rate and the payout rate are spoken. This episode shows no evaluation log.',
      },
    ],
    notes: [
      'Views, likes, comments, and the 561K subscriber count were read from the YouTube page on Dec 25, 2026. The page showed 894,732 views, 10,214 likes, and 670 comments. The player title and video id matched the watch URL.',
      'Chapter titles follow the video’s chapter list. CPI and PPI replay labels, the Tuesday order ticket, the Friday account panel, and the six-contract short were checked on HD frames.',
      'Independent checks use Yahoo NQ=F hourly and daily bars, the BLS July 2026 release dates for CPI and PPI, Topstep’s 50K Combine rules, Apex 50K plan summaries, and JJ Simon’s own July 25 and Sep 22, 2026 videos. Those other videos are his statements.',
      'This workbook page is analysis of a public video, not investment advice.',
    ],
  },
  {
    id: 'H_w4c63UF2c',
    title: 'He turned $400 into $200M, so I stole his Strategy',
    url: 'https://www.youtube.com/watch?v=H_w4c63UF2c',
    channel: 'Revelio Trading',
    published: 'Oct 21, 2026',
    duration: '13:19',
    views: '1,273,500',
    likes: '14,405',
    comments: '669',
    status: 'ready',
    summary:
      'Revelio Trading retells the 1983 Turtle experiment, then tests a long-only 20-day breakout on the S&P 500, Nasdaq, gold, silver, and Bitcoin from 2016 to 2026. The overnight test grows $100,000 to $1,332,967. A version that flattens at 4:30 p.m. New York and reopens at 6:00 p.m. ends at $1,842,938. He publishes a free TradingView indicator and walks through Nasdaq chart examples.',
    verdict:
      'A clear adaptation of the public Turtle breakout rules, with the overnight and day-trading slides shown in full. The 27.3% and 31.2% results are his backtest. The title’s $400-to-$200 million line is a published estimate of Richard Dennis’s own career, and the spoken lesson is the Turtle experiment and this five-market test.',
    stats: [
      { label: 'Title claim', value: '$400 to $200M' },
      { label: 'Overnight final equity', value: '$1,332,967' },
      { label: 'Overnight return a year', value: '27.3%' },
      { label: 'Overnight max drawdown', value: '−37.6%' },
      { label: 'Day-trading final equity', value: '$1,842,938' },
      { label: 'Day-trading return a year', value: '31.2%' },
    ],
    chapters: [
      {
        time: '0:00',
        title: 'The 1983 experiment',
        detail: 'Dennis and Eckhardt, the apprentice ad, two weeks of training',
      },
      {
        time: '2:16',
        title: 'How the rules became public',
        detail: 'Curtis Faith’s 2003 rules, Way of the Turtle, Michael Covel',
      },
      {
        time: '3:32',
        title: 'The Strategy',
        detail: '20-day breakout, 2 ATR stop, 10-day trailing exit',
      },
      {
        time: '4:53',
        title: 'The changes',
        detail: 'Five markets, long only, 2% of the high-water mark',
      },
      {
        time: '5:55',
        title: 'Results',
        detail: 'Overnight backtest, yearly table, financing log',
      },
      {
        time: '6:48',
        title: 'Day-trading version',
        detail: 'Close at 4:30 p.m., reopen at 6:00 p.m. New York',
      },
      {
        time: '7:44',
        title: 'Results for day trading',
        detail: '31.2% a year, profit factor 2.11, Bitcoin comparison',
      },
      {
        time: '8:34',
        title: 'Free indicator',
        detail: 'Turtle Breakout lines, daily update, day-trading schedule',
      },
      {
        time: '10:44',
        title: 'Trade examples',
        detail: 'Nasdaq winner, Nasdaq loss, longer Nasdaq trend, MU chart',
      },
      {
        time: '12:30',
        title: 'Does it still work today?',
        detail: 'His opinion, portfolio point, Dennis newspaper quote',
      },
    ],
    overview: [
      'The title points to Richard Dennis’s path from a $400 trading stake to an estimated $200 million. The opening frame checked here is an illustrated 1983 timeline with the line “Anyone can be a successful trader.”',
      'He tells the Dennis and Eckhardt argument, the apprentice advertisement, about 1,000 applicants, two weeks of training, and a first trading group in January 1984. He says Dennis trained just over 20 people and later raised some accounts as high as $2 million.',
      'The September 5, 1989 Wall Street Journal graphic on screen reports an 80% average annual compound return for 14 turtles from 1985 to mid-1989, with Barclay CTA Index 25.1% and S&P 500 19.2% beside it. He notes high drawdowns and lower trading costs, and he says later accounts credit the group with more than $100 million.',
      'He says the rules became public in 2003 after Curtis Faith objected to seminars priced up to $2,500 and a $999 rules sale. Faith’s free PDF, the charity request, and Way of the Turtle in 2007 are part of that chapter. He also says Michael Covel wrote the best-known Turtle book and was not an original turtle.',
      'The tested rule buys when price rises above the highest price of the last 20 days. There is no take profit. The trade exits at the first of two stops: a fixed stop 2 ATR below entry, using 20-day ATR, and a trailing stop at the lowest price of the last 10 days.',
      'Three changes are on the slide: the test markets are the S&P 500, Nasdaq, gold, silver, and Bitcoin; the test is long only; and each trade risks 2% of the highest equity the account has reached. The slide says pyramiding is not allowed by most prop firms.',
      'The overnight slide starts at $100,000 and ends at $1,332,967, with 27.3% a year, a −37.6% maximum drawdown, profit factor 1.88, Sharpe 1.04, 346 trades, and 45% winners. The log charges $466,932 of overnight financing across 10.7 years.',
      'His day-trading version keeps the same entry and stops, closes at 4:30 p.m. New York, and reopens at 6:00 p.m. if price is still above the stop. That slide ends at $1,842,938, with 31.2% a year, a −37.9% drawdown, profit factor 2.11, and Sharpe 1.31.',
      'The free indicator is Turtle Breakout - Revelio. Green is the 20-day high, orange is the 10-day low, and red is the active stop. The lines update once a day at 5:00 p.m. New York. He shows Nasdaq examples and a quick MU chart, then says a one-asset TradingView test misses the five-market portfolio.',
      'He closes with his opinion that the adapted rules still work, and with Dennis’s Market Wizards line that trading rules could be published in the newspaper and nobody would follow them. The description calls the video education and says backtests do not guarantee future results.',
    ],
    strategyDefinition:
      'A long-only breakout adaptation of the Turtle System 1 idea. Buy when price trades above the highest price of the last 20 completed days. Hold with no profit target. Exit at whichever comes first: a fixed stop 2 ATR below the entry, with ATR measured on the last 20 days, or a trailing stop at the lowest price of the last 10 days. Risk 2% of the account’s high-water mark on each trade. The day-trading version uses the same levels, goes flat at 4:30 p.m. New York, and re-enters at 6:00 p.m. only if price is still above the stop.',
    strategySteps: [
      {
        title: 'Markets and direction',
        body: 'The original turtles traded bonds, currencies, commodities, and other futures, long and short. This test trades five markets long only, because he says those markets have a long upward drift.',
        rows: [
          { label: 'Original markets', value: 'Bonds, currencies, commodities, and more' },
          { label: 'Test markets', value: 'S&P 500, Nasdaq, gold, silver, Bitcoin' },
          { label: 'Original direction', value: 'Long and short' },
          { label: 'Test direction', value: 'Long only' },
        ],
      },
      {
        title: 'Entry',
        body: 'Take the highest price of the last 20 days. Buy when price goes above that level. He says the entry needs no extra confirmation and no other indicator. The indicator draws that level as the green line and updates it once a day at 5:00 p.m. New York.',
        rows: [
          { label: 'Lookback', value: 'Highest price of the last 20 days' },
          { label: 'Trigger', value: 'Price trades above that high' },
          { label: 'Filter', value: 'None in the version taught here' },
        ],
      },
      {
        title: 'Stops',
        body: 'There is no take profit. The fixed stop sits 2 ATR below the entry and stays there. ATR uses the last 20 days. The trailing stop is the lowest price of the last 10 days and is recalculated daily. Exit at whichever stop is reached first. After a rise, the trailing stop can sit above the entry, so a stop exit can still be a profit.',
        rows: [
          { label: 'Fixed stop', value: '2 ATR below entry, never moved' },
          { label: 'ATR window', value: 'Last 20 days' },
          { label: 'Trailing stop', value: 'Lowest price of the last 10 days' },
          { label: 'Exit', value: 'The first stop that is hit' },
        ],
      },
      {
        title: 'Risk',
        body: 'Original turtles added to winning positions. This test uses 2% per trade, measured on the high-water mark, meaning 2% of the highest equity the account has ever reached. The slide says pyramiding is not allowed by most prop firms.',
        rows: [
          { label: 'Risk per trade', value: '2% of the high-water mark' },
          { label: 'Adds', value: 'No pyramiding in this test' },
          { label: 'Portfolio', value: 'Five markets can each have a trade' },
        ],
      },
      {
        title: 'Day-trading schedule',
        body: 'The day-trading version keeps the same levels. At 4:30 p.m. New York it closes the position. At 6:00 p.m. it reopens only if price is still above the stop. He says this skips overnight financing and a wider overnight spread, and it pays the spread again while missing about 90 minutes.',
        rows: [
          { label: 'Daily close', value: '4:30 p.m. New York' },
          { label: 'Re-entry', value: '6:00 p.m. New York, if still above the stop' },
          { label: 'Indicator default', value: 'Day-trading mode uses those same times' },
        ],
      },
      {
        title: 'How the indicator is used',
        body: 'Turtle Breakout - Revelio is a free open-code indicator for 1-minute to 30-minute charts. He says changing the timeframe changes the view and leaves the strategy unchanged. Blue shading marks time in the trade. The public indicator page says it draws and alerts, and it places no orders.',
        rows: [
          { label: 'Green line', value: '20-day high, the entry level' },
          { label: 'Orange line', value: '10-day low, the trailing stop' },
          { label: 'Red line', value: 'The active stop for the open trade' },
          { label: 'Daily update', value: '5:00 p.m. New York' },
        ],
      },
    ],
    tradeExample: [
      {
        stage: 'Setup',
        action: 'Wait for the daily levels',
        example:
          'On the Nasdaq frames the indicator is set to 20, 10, 20, and 2, with the day-trading times 16:30 and 18:00. The green line is the entry band for the next session.',
      },
      {
        stage: 'Entry',
        action: 'Buy the 20-day breakout',
        example:
          'The small-profit Nasdaq example enters near September 21–22, 2026, on the US Tech 100 cash chart. A light triangle marks the first entry and blue shading covers the hold.',
      },
      {
        stage: 'Hold',
        action: 'Stay with the trend',
        example:
          'That Nasdaq hold runs from late September into mid-October. The green band steps up, and the chart’s high label reaches 31,366.6.',
      },
      {
        stage: 'Exit',
        action: 'Leave at the trailing stop',
        example:
          'He says the last Nasdaq trade closed with a small profit because price fell back to the trailing stop. The exit mark sits near October 14–15, and he says the stop kept the trade out of the deeper drop that followed.',
      },
      {
        stage: 'Loss',
        action: 'Take the stop when the breakout fails',
        example:
          'A later Nasdaq frame is stamped Thu 27 Aug ’26. He says that trade was lost: entry on the 20-day breakout, exit on the red stop after the August decline.',
      },
      {
        stage: 'Larger trend',
        action: 'Let a winner run for weeks',
        example:
          'An earlier Nasdaq frame is stamped Tue 07 Apr ’26. He says that trade caught a Nasdaq trend that made more than 17% in less than two months. The shading runs from early April into early June.',
      },
      {
        stage: 'Other market',
        action: 'Try the same indicator on a stock',
        example:
          'The MU 30-minute chart runs from April 16, 2026 toward November. He says a quick stock test looked incredibly good on first impression, and he asks viewers to do their own research.',
      },
    ],
    factChecks: [
      {
        claim: 'The title: he turned $400 into $200 million',
        check:
          'The September 5, 1989 Wall Street Journal reprint says Richard Dennis turned a $400 grubstake into an estimated $200 million or so in 18 years. Schwager’s Market Wizards says Dennis borrowed $1,600, paid $1,200 for a MidAmerica seat, and had $400 left to trade, and that the later fortune has been estimated by some to approach $200 million. Those are published estimates of Dennis’s career. The 8-second frame shows the 1983 timeline, and the spoken lesson is the Turtle experiment.',
        status: 'partial',
      },
      {
        claim: 'Fourteen turtles averaged 80% a year',
        check:
          'The on-screen Journal graphic and the 1989 reprint both report an 80% average annual compound return for 14 traders over 4.5 years. The same table lists Barclay CTA Index 25.10% and S&P 500 19.20%. The footnote says the returns overstate ordinary performance because commissions were small or zero and there were no management fees through the first quarter of 1988, while the traders received no interest credit. The worst quarter in that table is −54.7%, Michael Cavallo’s range. Dennis later told Schwager that 23 people were trained, three were dropped, and the other twenty averaged about 100% a year. The video follows the Journal’s 80% figure for 14 traders.',
        status: 'confirmed',
      },
      {
        claim: 'Just over 20 people were trained, starting small and later reaching $2 million',
        check:
          'The Journal says about 1,000 applicants answered each ad, 13 were chosen in 1984 and 10 in 1985, and three were dropped, leaving 20. That matches “just over 20” trained. The same article says each student received $1 million after the classroom work. Curtis Faith writes that the first month was a trial account, that some turtles later received $1 million, and that he received $2 million. The video’s “later up to $2 million” matches Faith’s account. The Journal’s $1 million figure is the classroom-end amount.',
        status: 'partial',
      },
      {
        claim: 'The turtle name came from a farm in Asia',
        check:
          'The video says Dennis had visited a turtle farm in Asia and said he could raise traders the same way. The Journal says Dennis had just returned from Asia and described the plan as growing traders the way they grow turtles in Singapore. Faith’s Way of the Turtle also places the remark at a turtle farm in Singapore. The Asia wording is the broader version of that Singapore account.',
        status: 'partial',
      },
      {
        claim: 'Later accounts credit the turtles with more than $100 million',
        check:
          'The video says there is no audited dollar total, and that later reports credit more than $100 million. Faith’s 2007 book says the turtles earned more than $100 million for Dennis over the next four years. That later figure is a participant’s account. The Journal article reports percentage returns for 14 traders and gives no audited group profit total.',
        status: 'partial',
      },
      {
        claim: 'The rules became public in 2003 after paid seminars and a $999 sale',
        check:
          'The Original Turtle Trading Rules document is copyright 2003. It says TurtleTrader.com offered the rules for $999, and that a former turtle sold products priced from $29.95 to $2,500. It calls the website sale intellectual-property theft and asks readers to donate to charity. Elite Trader posted the free release on April 12, 2003. Way of the Turtle is copyright 2007. The 2003 document describes the website operator as someone who was not a turtle. The video names that operator as Michael Covel.',
        status: 'confirmed',
      },
      {
        claim: 'The strategy taught here is the original Turtle system',
        check:
          'Faith’s rules give System 1 as a long and short entry one tick beyond the 20-day high or low, a skip when the prior breakout would have won, a 55-day failsafe, a 2N stop, a 10-day exit, pyramiding, and unit size from N. System 2 is the 55-day breakout with a 20-day exit. The video’s test keeps the 20-day entry, the 2 ATR stop, and the 10-day exit, and it is long only. The three-changes slide covers markets, direction, and pyramiding. The skip rule, the 55-day failsafe, shorts, and N-based unit size are outside that slide.',
        status: 'partial',
      },
      {
        claim: 'The overnight test turned $100,000 into $1,332,967',
        check:
          'The results slide, the yearly table, and the backtest log all show $1,332,967, 27.3% a year, −37.6% maximum drawdown, profit factor 1.88, and 346 trades. Compounding the rounded yearly returns from $100,000 ends at $1,332,206, close to the displayed equity. A 27.3% compound rate over the log’s 10.7 years reaches about 27.39%. The five market trade counts are 66, 70, 79, 64, and 67, which sum to 346. Weighted by the displayed win rates, the winners are about 44.9%, matching 45%. These figures are his backtest. The portfolio code, feed, spread model, and swap model are the inputs behind them.',
        status: 'self-reported',
      },
      {
        claim: 'Overnight financing took $466,932, about 27% of gross profit',
        check:
          'The log shows spread $4,370, overnight financing $466,932, and gross trading profit $1,704,269. The five market financing rows are $73,986, $156,352, $109,105, $83,182, and $44,306, which sum to $466,931, one dollar under the displayed total. $466,932 divided by $1,704,269 is 27.4%. $466,932 divided by 346 trades is $1,349.51, matching the log’s $1,350 per trade. The dollar log is his backtest output.',
        status: 'self-reported',
      },
      {
        claim: 'The day-trading version finished at $1,842,938 and 31.2% a year',
        check:
          'The comparison slide shows overnight $1,332,967, 27.3%, −37.6%, 1.88, and 1.04, against day trading $1,842,938, 31.2%, −37.9%, 2.11, and 1.31. A 31.2% compound rate on $100,000 over 10.7 years matches $1,842,938. The market slide shows Bitcoin’s profit factor moving from 3.01 to 2.72, while the S&P 500, Nasdaq, gold, and silver profit factors rise. The one-asset slide’s trade-count averages sum to 32.2 a year. The yearly day-trading overlay was not clean enough to quote. These results are his second backtest.',
        status: 'self-reported',
      },
      {
        claim: 'Closing at 4:30 p.m. fits prop-firm hours',
        check:
          'The checked frame is Lucid Trading’s Allowed Trading Times page. LucidPro, LucidFlex, and LucidDirect must be flat by 4:45 p.m. Eastern, and trading resumes at 6:00 p.m. Eastern. The live help page on December 25, 2026 lists the same hours and is dated August 26, 2026. The video frame shows August 27, 2026. His 4:30 p.m. close is 15 minutes before that Lucid cutoff. Lucid is one firm’s schedule. Other firms can set a different cutoff.',
        status: 'partial',
      },
      {
        claim: 'The free indicator follows the spoken rules',
        check:
          'The TradingView page for Turtle Breakout - Revelio is dated October 12 and was public before the October 21 video. It describes a long-only 20-day high entry, a fixed 2 ATR stop with Wilder 20-day ATR, a 10-day low trailing exit, trading days from 17:00 to 17:00 New York, and a day-trading mode that closes at 16:30 and re-enters from 18:00 if price is still above the stop. It says the script draws and alerts, and that a same-candle entry and stop is treated as a stop. The Nasdaq frames show those inputs and the 16:30 and 18:00 schedule.',
        status: 'confirmed',
      },
      {
        claim: 'The last Nasdaq trade made a small profit and avoided the later drop',
        check:
          'The frame is US Tech 100 Cash, 30 minutes, IG, with the axis running from September 18 to October 20. Yahoo ^NDX on September 21, 2026 made a high of 30,557.34, above the prior 20-day high of 29,752.78. The chart label 31,366.6 is 5.23 points above the Yahoo October 6 high of 31,361.37. NQ=F that day reached 31,616.50, so the chart sits closer to the cash index. Yahoo’s October 14 low of 29,861.06 broke the prior 10-day low of 30,274.65. October 16 then printed a low of 29,073.29 and a close of 29,187.55, and the chart candle close is 29,195.1. The small-profit label is his reading of the indicator exit. IG cash and ^NDX can differ by a few points.',
        status: 'partial',
      },
      {
        claim: 'A later Nasdaq breakout was a loss',
        check:
          'The loss frame is stamped Thu 27 Aug ’26, and the 30-minute close 29,463.2 sits inside Yahoo ^NDX’s August 27 range. Yahoo’s August 5 high of 29,946.94 cleared the prior 20-day high of 29,856.94. August 20 then printed a low of 29,118.07. The chart labels include 29,195.3 and 29,115.8 near the exit area. The losing result is the indicator’s chart markup. The public cash index did break out in early August and then sold off.',
        status: 'partial',
      },
      {
        claim: 'One Nasdaq trade caught a trend of more than 17% in less than two months',
        check:
          'The frame is stamped Tue 07 Apr ’26, and the shading runs into early June. Yahoo ^NDX first cleared its prior 20-day high on April 10, with a high of 25,226.06 against 25,097.45. NQ=F first cleared its own 20-day high on April 8. From the ^NDX April 10 close of 25,116.34 to the June 3 high of 30,762.20 is 22.48%. June 5 then printed a low of 28,929.88, below the prior 10-day low of 29,040.04. From the April 10 close to the June 5 close of 28,957.60 is 15.29%. The index trend into the June high is larger than 17%. The closed-trade percentage is a chart reading, and a June 5 trailing exit gives back part of that rise.',
        status: 'partial',
      },
      {
        claim: 'The same indicator looked strong on stocks',
        check:
          'The MU frame is a 30-minute chart stamped Thu 16 Apr ’26, with the axis running into November. Yahoo MU’s April 16 high was 462.34, still under that day’s prior 20-day high of 471.34. April 17 made a high of 470.97 and cleared the updated 20-day high. The highest Yahoo high in 2026 through October 21 is 1,255.00 on June 25, and the October 20 close is 896.07. The chart’s later rise toward the 1,200s and later drop toward the 900s fit that path. His “incredibly good” first impression is his reading of a short stock test.',
        status: 'self-reported',
      },
      {
        claim: 'Dennis said the rules could be published and still go unused',
        check:
          'In Market Wizards, Dennis says he always tells people that trading rules could be published in the newspaper and no one would follow them, and that the key is consistency and discipline. The video’s closing quote matches that passage. The book was published in 1989, the year the video cites.',
        status: 'confirmed',
      },
    ],
    marketTable: [
      {
        item: 'September 21 cash breakout',
        video: 'Small-profit Nasdaq entry near September 21–22 on US Tech 100 Cash',
        record: 'Yahoo ^NDX September 21 high 30,557.34, prior 20-day high 29,752.78',
      },
      {
        item: 'October 6 chart high',
        video: 'Nasdaq frame label 31,366.6 during the shaded hold',
        record: 'Yahoo ^NDX October 6 high 31,361.37; NQ=F high 31,616.50',
      },
      {
        item: 'October 14 trailing exit',
        video: 'Exit mark near October 14–15, then a deeper drop',
        record: 'Yahoo ^NDX October 14 low 29,861.06; prior 10-day low 30,274.65',
      },
      {
        item: 'October 16 cash close',
        video: 'Chart candle close 29,195.1 after the exit',
        record: 'Yahoo ^NDX October 16 low 29,073.29, close 29,187.55',
      },
      {
        item: 'August 5 cash breakout',
        video: 'Losing Nasdaq entry on the 20-day breakout',
        record: 'Yahoo ^NDX August 5 high 29,946.94, prior 20-day high 29,856.94',
      },
      {
        item: 'August 27 loss frame',
        video: 'Stamp Thu 27 Aug ’26, close 29,463.2',
        record: 'Yahoo ^NDX August 27 high 29,643.53, low 29,366.42, close 29,641.56',
      },
      {
        item: 'April trend window',
        video: 'Frame stamped Tue 07 Apr ’26; more than 17% in under two months',
        record: 'Yahoo ^NDX first 20-day break April 10 high 25,226.06; June 3 high 30,762.20',
      },
      {
        item: 'June 5 trail window',
        video: 'Shaded Nasdaq trend ends in early June',
        record: 'Yahoo ^NDX June 5 low 28,929.88, close 28,957.60; prior 10-day low 29,040.04',
      },
      {
        item: 'MU stock chart',
        video: 'MU 30-minute chart from April 16, 2026, later high near the 1,200s',
        record: 'Yahoo MU June 25 high 1,255.00; October 20 close 896.07',
      },
      {
        item: 'Overnight equity math',
        video: '$100,000 to $1,332,967, 27.3% a year, 10.7 years',
        record: 'Compound rate over 10.7 years is 27.39%. Rounded yearly returns compound to $1,332,206',
      },
      {
        item: 'Trade-count sum',
        video: 'Bitcoin 66, S&P 500 70, Nasdaq 79, gold 64, silver 67',
        record: '66 + 70 + 79 + 64 + 67 = 346',
      },
      {
        item: 'Financing per trade',
        video: '$466,932 overnight financing, about $1,350 per trade',
        record: '$466,932 / 346 = $1,349.51. Market rows sum to $466,931',
      },
    ],
    risks: [
      'The 27.3% and 31.2% figures are backtest results on five markets from 2016 to 2026. The description says those results do not guarantee future results, and leveraged products can lose money.',
      'The test is long only on markets he describes as having upward drift. A long-only breakout system takes its return from that drift plus the trend rules. A flat or falling decade would be a different test.',
      'The overnight maximum drawdown is −37.6%, and the day-trading drawdown is −37.9%. The yearly table shows −37.6% in 2018, −32.9% in 2022, and −30.0% in 2026.',
      '2018 finished −13.4% and 2022 finished −25.9% in the overnight table. Two losing years sit inside an otherwise strong sample.',
      'Bitcoin’s overnight profit factor is 3.01 on 66 trades. He notes that the sample is small. The day-trading version lowers that Bitcoin profit factor to 2.72.',
      'Overnight financing is $466,932 in his log, 27.4% of the $1,704,269 gross trading profit. A different swap schedule or a cash account changes that cost.',
      'The day-trading version still holds across many sessions. It goes flat at 4:30 p.m. and can reopen at 6:00 p.m. The extra spread and the missing 90 minutes are part of that schedule.',
      'Two percent of the high-water mark is the risk on one trade. Five markets can be open together, so the account can carry more than 2% at once. The original turtle rules also capped correlated positions.',
      'The fixed stop is 2 ATR and does not move. A gap through the stop can fill beyond the planned 2% loss.',
      'Breakout systems take many small losses. The overnight win rate on the slide is 45%. The result depends on the few trends that run.',
      'The indicator draws levels and alerts. The TradingView page says it places no orders, and that an entry and a stop inside the same candle are treated as a stop.',
      'Different feeds print slightly different highs and lows. The Nasdaq frames are IG US Tech 100 cash, and those prints sit a few points away from Yahoo ^NDX.',
      'The public Turtle rules include shorts, a skip rule, a 55-day failsafe, pyramiding, and unit size from N. A trader following only the three changes on the slide is trading this adaptation.',
      'The Journal’s 80% turtle return came with small or no commissions, no management fees through early 1988, and no interest credit. That historical figure is a different object from this 2026 backtest.',
      'Prop-firm hours differ. Lucid’s checked cutoff is 4:45 p.m. Eastern. A firm that requires an earlier flatten, or that allows overnight holds, changes how the day-trading schedule is used.',
    ],
    gaps: [
      {
        gap: 'The portfolio backtest file',
        why: 'The slides and the log show the results. The five-market code, data feed, contract specs, spread, and swap assumptions are the inputs behind those numbers.',
      },
      {
        gap: 'A readable day-trading yearly table',
        why: 'The overnight yearly returns were checked on the results frame. The day-trading yearly overlay was mid-transition and too soft to quote.',
      },
      {
        gap: 'Printed fills for the Nasdaq examples',
        why: 'The charts show triangles, crosses, and shading. Entry price, exit price, and the closed-trade percentage are read from the chart rather than from a trade ticket.',
      },
      {
        gap: 'The April 7 stamp versus the cash breakout',
        why: 'The longer Nasdaq frame is stamped April 7. Yahoo ^NDX first cleared its 20-day high on April 10. The IG cash feed used on the chart was not independently downloaded.',
      },
      {
        gap: 'An audited Turtle profit total',
        why: 'The video says later reports credit more than $100 million and that no audited total is available. The Journal table reports percentage returns.',
      },
      {
        gap: 'A survey of prop-firm pyramiding rules',
        why: 'The changes slide says pyramiding is not allowed by most prop firms. The checked firm page is Lucid’s trading-hours article.',
      },
      {
        gap: 'The stock-test sample',
        why: 'The MU chart is one example. He calls the stock result a first impression and gives no trade count, date range, or portfolio result for stocks.',
      },
    ],
    notes: [
      'Views, likes, comments, and the 43.5K subscriber count were read from the YouTube page on Dec 25, 2026. The page showed 1,273,500 views, 14,405 likes, and 669 comments. The player title and video id matched the watch URL.',
      'Chapter titles follow the video’s chapter list. The Journal graphic, changes slide, result slides, financing log, Lucid hours frame, indicator charts, and the one-asset slide were checked on HD frames.',
      'Independent checks use the September 5, 1989 Wall Street Journal reprint, Schwager’s Market Wizards, Faith’s 2003 rules and 2007 book, the TradingView indicator page, Lucid Trading’s hours page, and Yahoo ^NDX, NQ=F, and MU daily bars.',
      'Yahoo daily history covered January 2 through October 21, 2026. The Nasdaq and MU examples are compared with those daily bars.',
      'This workbook page reviews a public video for study.',
    ],
  },
  {
    id: '2hyqdVF0JVk',
    title:
      '12x CHAMPION Reveals His “3-TOUCH” Strategy That Won Robbins Cup (Step-by-Step)',
    url: 'https://www.youtube.com/watch?v=2hyqdVF0JVk',
    channel: 'IQCapital',
    published: 'Aug 28, 2026',
    duration: '51:38',
    views: '633,678',
    likes: '8,255',
    comments: '773',
    status: 'ready',
    summary:
      'IQCapital flies Patrick Nill to Dubai and films a whiteboard lesson on his range and breakout process. The host calls him a 12-time Robbins World champion. Nill describes fair-value zones, a third-touch preference, range trades from one side of a zone to the other, and breakout entries after confirmation. He withholds the exact rules for drawing and resizing the zones.',
    verdict:
      'Useful as a discretionary range-and-breakout lesson, with the zone rules left incomplete. The official record supports 12 completed top-five finishes and two Global Cup forex wins. The title’s 12 championships, and the host’s line that he won each title, go beyond that record.',
    stats: [
      { label: 'Completed top-five finishes', value: '12' },
      { label: 'Official first-place finishes', value: '2' },
      { label: '2026 forex rank, Dec 23', value: '1st, +497.8%' },
      { label: 'Decision chart', value: '15-minute' },
      { label: 'Spoken World Cup win rate', value: '60–75%' },
      { label: 'April 20, 2020 WTI low', value: '−$40.32' },
    ],
    chapters: [
      {
        time: '0:00',
        title: 'Why a 12x World Champion Says His Strategy Is Simple',
        detail: 'Trophy graphic, first-place claim, and the opening range sketch',
      },
      {
        time: '2:36',
        title: 'Full Range Model: Fair Value to Fair Value at 3 to 1',
        detail: 'Zones after a large move, range entries, breakout confirmation',
      },
      {
        time: '19:37',
        title: 'The 3-Touch Rule: When a Range Is Ready to Break Out',
        detail: 'Third touch, small zones, aligned ranges, 15-minute decisions',
      },
      {
        time: '33:18',
        title: 'Never Move Your Stop: The Oil Trade That Hit Minus 42',
        detail: 'Fixed stop rule, Corona oil story, losing streaks, oil pause',
      },
    ],
    overview: [
      'The opening frame shows 12 trophy plaques under Patrick Nill’s name. The readable plaques are top-five finishes from 2020–2021 through 2025. Two of them are first place in the Global Cup forex contest. The 2024–2025 Global Cup forex third-place plaque appears twice, and the May 2026 Global Cup forex third place is not on that stack.',
      'The host says Nill is first in the Robbins World Cup and has finished top five 12 times. The description calls him a 12-time top-five finisher. Later host narration calls him a 12-time champion who won each title. Those three descriptions do not say the same thing.',
      'Nill says markets spend about 70% of the time in ranges and 20% to 30% in trends. He marks a fair-value zone after a large dump or rally. He says there are rules for drawing the zone and does not give those rules on camera.',
      'A range trade uses a limit order at one extreme and a target at the other side. He usually takes no partials on that trade. The stop comes from structure, a volume-profile zone, or a distance that still leaves reward of more than three times the risk.',
      'A breakout needs confirmation. One version is a candle that breaks out and a next candle that closes beyond it, or a dip back into the zone that then closes higher. He often rests a limit order rather than chasing with a market order. He likes a third touch before he treats the range as ready.',
      'Small zones after large moves are the breakout setups he prefers, because the reward can reach about eight times the risk. A large zone can leave the breakout under two-to-one, and he would rather trade that zone as a range. Ranges that line up at the same level are the ones he likes most.',
      'The decision chart is the 15-minute chart. He checks the 4-hour chart for context and sometimes uses a 5-minute or 3-minute chart for the entry. An earlier transcript line says “50 minute”; the host then asks about 15 minutes and Nill agrees that 15 minutes is the chart he uses for the decision.',
      'He trails a stop under a new fair-value zone after a breakout, and he also says a stop should stay where it was placed. Those are two different stop actions: advancing a stop after new structure, and widening a stop to avoid a loss. The second one is the rule he says he broke on the Corona oil trade.',
      'He mostly trades DAX and oil, with a little gold. Private accounts sometimes use other futures, about one or two trades a week. He wants a profit factor near 2. He says World Cup years have finished with a 60% to 75% win rate, and that his worst streak was about 15 losses.',
      'He says he stopped trading oil after March or the start of April 2026, after losses around the start of the Iran war, and that the pause had lasted about four months by the interview. The lesson is interrupted by IQ Capital challenge offers. The description says the video is education, not trading advice.',
    ],
    strategyDefinition:
      'A discretionary fair-value range method. After a large move, mark a zone and wait for the range to show about three touches. Trade the range with a limit order at one extreme and a target at the other side, usually without partials. Trade a breakout only after confirmation, preferably from a small zone after a large move, with reward of more than three times the risk. Place the stop from structure or volume profile, and leave that stop in place. Decide on the 15-minute chart, with the 4-hour chart for context.',
    strategySteps: [
      {
        title: 'Market and timeframe',
        body: 'Nill says he mostly trades DAX and oil, plus a little gold. The 4-hour chart is the big picture. The 15-minute chart is where he makes the decision. A 5-minute or 3-minute chart is sometimes used to tighten the entry when the target is close.',
        rows: [
          { label: 'Main markets', value: 'DAX and oil, some gold' },
          { label: 'Context', value: '4-hour chart' },
          { label: 'Decision chart', value: '15-minute chart' },
          { label: 'Execution', value: 'Sometimes 5-minute or 3-minute' },
        ],
      },
      {
        title: 'Mark the zone',
        body: 'After a large dump or rally, he marks a fair-value range. He says the drawing rules are private, including when he widens or shrinks the zone. A small zone after a large move is the breakout shape he prefers. A large zone is more useful as a range trade.',
        rows: [
          { label: 'Setup', value: 'Zone after a large move' },
          { label: 'Zone rules', value: 'Withheld in the interview' },
          { label: 'Breakout preference', value: 'Small zone, reward near 8' },
          { label: 'Range preference', value: 'Larger zone, or two aligned zones' },
        ],
      },
      {
        title: 'Wait for the third touch',
        body: 'He can see a range earlier, and he prefers to wait for a third confirmation before calling it ready. He says that wait improves the breakout odds and sometimes leaves him out of the move. A range that finishes in the evening is skipped, because he will not be watching overnight.',
        rows: [
          { label: 'Preferred count', value: 'Third touch or third confirmation' },
          { label: 'Evening range', value: 'Skipped if he cannot watch it' },
          { label: 'News and 2:00 p.m.', value: 'Times he may stand aside' },
        ],
      },
      {
        title: 'Range trade',
        body: 'In a quiet range he places a limit order at the edge and targets the other side. He says he usually takes no partials on that trade. If structure is unclear, he sizes the stop so the target still pays more than three times the risk. At home he also uses market profile and volume profile to place the stop.',
        rows: [
          { label: 'Entry', value: 'Limit order at the range extreme' },
          { label: 'Target', value: 'The other side of the zone' },
          { label: 'Partials', value: 'Usually none on the range trade' },
          { label: 'Reward to risk', value: 'More than 3' },
        ],
      },
      {
        title: 'Breakout trade',
        body: 'He waits for confirmation: a breakout candle followed by a close beyond it, or a dip back into the zone that closes back out. He often uses a limit order and hopes for a fill. A failed break that reclaims the range is the long he calls the perfect entry, with a small stop and room for the move to continue. On a multi-contract breakout he may take about 30% at the first objective.',
        rows: [
          { label: 'Confirmation', value: 'Close beyond the zone, or reclaim after a dip' },
          { label: 'Order', value: 'Often a limit order' },
          { label: 'Failed-break long', value: 'Sweep below the range, then reclaim' },
          { label: 'Partial', value: 'About 30% if several contracts are on' },
        ],
      },
      {
        title: 'Stops and targets',
        body: 'The stop is chosen from structure first, then position size is chosen to fit the stop. Stops in his examples run from about 30 points to about 200 points. After a breakout he may move the stop under a new fair-value zone. He treats widening a stop as a red flag. If there is no next zone, he may copy the initial move and use that distance as the target, or trail and manage the stop.',
        rows: [
          { label: 'Stop source', value: 'Structure, volume profile, or reward above 3' },
          { label: 'Size', value: 'Contracts chosen after the stop distance' },
          { label: 'Trail', value: 'Stop under a new fair-value zone' },
          { label: 'Hard rule', value: 'Do not widen the original stop' },
        ],
      },
      {
        title: 'When he stands aside',
        body: 'He avoids a fresh trade just before important news, and he is careful around 2:00 p.m. He says a fast trend, such as oil moving more than 20% in two weeks, is hard for this method because he expects the move to come back. After four losses in a day he usually stops. A streak near 15 losses would make him review whether the trades followed his rules.',
        rows: [
          { label: 'Daily pause', value: 'Often after four losses' },
          { label: 'Worst streak he cites', value: 'About 15 losses' },
          { label: 'Trend he struggles with', value: 'Oil move above 20% in two weeks' },
          { label: 'Profit factor aim', value: 'About 2' },
        ],
      },
    ],
    tradeExample: [
      {
        stage: 'Context',
        action: 'Use the whiteboard sketch, then the spoken oil story',
        example:
          'The teaching frames are hand-drawn ranges, not a dated DAX or oil chart. The only specific trade story is the Corona oil loss, told without a ticket, contract month, or entry price.',
      },
      {
        stage: 'Range plan',
        action: 'Buy or sell the edge of a marked zone',
        example:
          'On the board, a range sits between two horizontal lines. The range idea is a limit order at one edge and a target at the other edge, with the stop beyond the zone or at a distance that keeps reward above three times risk.',
      },
      {
        stage: 'Breakout plan',
        action: 'Wait for the third touch and a confirming close',
        example:
          'The later board adds a sweep under the range and a reclaim. He calls that reclaim the preferred long, with a small stop and a target beyond the top of the range if the move continues.',
      },
      {
        stage: 'Oil loss',
        action: 'Hold without a stop as the price keeps falling',
        example:
          'He says oil had already fallen from about 60 toward 40, 20, and 15. He left the position without a stop, cancelled later around 10, 8, and 7, and says the price then reached minus 42. No chart of that trade is shown.',
      },
      {
        stage: 'Record check',
        action: 'Compare the spoken path with public crude prices',
        example:
          'Yahoo CL=F shows an early-January 2020 high of 65.65, a March 18 low of 20.06, and an April 20 low of −40.32 with a close of −37.63. The CFTC interim report gives the same April 20 low of −$40.32. The collapse and the negative print are public. The minus-42 low, the fills, and the loss amount are his account.',
      },
    ],
    factChecks: [
      {
        claim: 'Nill is a 12-time Robbins World champion who won each title',
        check:
          'The official historical standings and the current standings page show two first-place finishes: 2021–2022 Global Cup forex at 94.50%, and 2022–2023 Global Cup forex at 219.10%. The completed annual World Cup forex results in that record are second, second, second, fourth, and second. “12-time champion” and “won each title” overstate a record of two championship wins.',
        status: 'overstated',
      },
      {
        claim: 'He has finished top five 12 times',
        check:
          'Twelve completed top-five results are on the official pages: 2020–2021 Global Cup futures fourth at 125.70%; 2021 World Cup forex second at 229.20%; 2021–2022 Global Cup forex first at 94.50% and Global Cup futures third at 94.50%; 2022 World Cup forex second at 245.70%; 2022–2023 Global Cup forex first at 219.10%; 2023 World Cup forex second at 81.50%; 2023–2024 Global Cup forex second at 72.20%; 2024 World Cup forex fourth at 112.90%; 2024–2025 Global Cup forex third at 97.80%; 2025 World Cup forex second at 202.10%; and 2025–2026 Global Cup forex third at 100.5%. That last contest ended May 29, 2026, before this August 28 video. The description’s top-five wording matches that count. The trophy stack shows 12 plaques, including a duplicate 2024–2025 plaque and omitting the May 2026 third.',
        status: 'confirmed',
      },
      {
        claim: 'He was first in the Robbins World Cup when the video was published',
        check:
          'The official standings read on December 25, 2026, for the period January 1 through December 23, show Patrick Nill first in the 2026 World Cup Championship of Forex Trading at 497.8%. The same page shows him second in the 2026–2027 Global Cup forex contest at 61.7%, and he is not in the 2026 futures top five. An August 28 standings snapshot was not available in this check, so the publication-day rank stays open. The later official page does show him leading the annual forex contest.',
        status: 'partial',
      },
      {
        claim: 'The trophy graphic matches the official places and returns',
        check:
          'The readable plaques match the official table: 2025 second at 202.10%, 2024–2025 third at 97.80%, 2024 fourth at 112.90%, 2023–2024 second at 72.20%, 2023 second at 81.50%, 2022–2023 first at 219.10%, 2022 second at 245.70%, 2021–2022 first at 94.50% and futures third at 94.50%, 2021 second at 229.20%, and 2020–2021 futures fourth at 125.70%. The 2024 plaque says fourth place and 112.90%, matching the official fourth rather than a second-place finish.',
        status: 'confirmed',
      },
      {
        claim: 'The Corona oil trade ran to minus 42 after he traded without a stop',
        check:
          'Yahoo CL=F April 20, 2020, opened at 17.73, traded as low as −40.32, and closed at −37.63. The CFTC interim staff report says the May 2020 WTI contract reached −$40.32 and settled at −$37.63. Early January 2020 prints were near 60 to 65, and the March 18 low was 20.06. The crash and the negative prices are confirmed. A low of minus 42 is about $1.68 beyond the −40.32 low in those records. His entry, size, and cancellation prices are not on a public ticket.',
        status: 'partial',
      },
      {
        claim: 'He said the oil mistake was five years ago',
        check:
          'The video is dated August 28, 2026. The negative WTI session was April 20, 2020, a little more than six years earlier. The event matches the Corona oil crash. The “five years” timing is short of that date.',
        status: 'partial',
      },
      {
        claim: 'He stopped trading oil after March or early April 2026 because a war move did not fit the method',
        check:
          'Yahoo CL=F closed at 67.02 on February 27, 2026, and at 98.71 on March 13, a rise of 47.3% in ten sessions. March 9 also printed a high of 119.48. Public reports describe a March 2026 oil surge tied to the Iran war. A move of more than 20% in two weeks fits that tape. His own losses and the decision to pause oil are self-reported.',
        status: 'partial',
      },
      {
        claim: 'World Cup years finished with a 60% to 75% win rate, and the worst streak was about 15 losses',
        check:
          'Those figures are spoken by Nill. The contest standings publish net percentage returns, and they do not publish his win rate, profit factor, or losing-streak length. No trade log is shown.',
        status: 'self-reported',
      },
      {
        claim: 'Markets range about 70% of the time and trend 20% to 30% of the time',
        check:
          'This is his market description on the whiteboard. The video shows no sample, market list, or definition of a range day that would let the 70% figure be recomputed.',
        status: 'self-reported',
      },
      {
        claim: 'The lesson shows the exact strategy that won the titles, step by step',
        check:
          'The whiteboard shows ranges, sweeps, and targets. Nill says several times that the rules for drawing, widening, and shrinking the zones are not being given. Confirmation, stops, and targets are described. The zone definition that starts the process is incomplete.',
        status: 'partial',
      },
      {
        claim: 'The Robbins Cup is the contest named in the title',
        check:
          'The official site uses World Cup Trading Championships and Global Cup Trading Championships. The percentages on the plaques match that organiser’s standings. “Robbins Cup” is the video’s name for the same contest family.',
        status: 'confirmed',
      },
    ],
    marketTable: [
      {
        item: '2025 annual forex',
        video: 'Top plaque: second place, 202.10%',
        record: 'Official final: Patrick Nill, 2nd, 202.10%; winner Pau Perdices Bellet, 600.9%',
      },
      {
        item: '2024 annual forex',
        video: 'Plaque: fourth place, 112.90%',
        record: 'Official historical table: 4th, 112.90%',
      },
      {
        item: '2022–2023 Global Cup forex',
        video: 'Plaque: first place, 219.10%',
        record: 'Official historical table: 1st, 219.10%',
      },
      {
        item: '2021–2022 Global Cup forex',
        video: 'Plaque: first place, 94.50%',
        record: 'Official historical table: 1st, 94.50%',
      },
      {
        item: '2025–2026 Global Cup forex',
        video: 'Not on the opening trophy stack',
        record: 'Official final through May 29, 2026: Patrick Nill, 3rd, 100.5%',
      },
      {
        item: '2026 annual forex, interim',
        video: 'Host says he is currently first',
        record: 'Official standings through December 23, 2026: 1st, 497.8%',
      },
      {
        item: 'January 2020 crude',
        video: 'Oil story starts near 60',
        record: 'Yahoo CL=F January 8, 2020 high 65.65, close 59.61',
      },
      {
        item: 'March 18, 2020 crude',
        video: 'Spoken path through 20 and 15',
        record: 'Yahoo CL=F March 18 low 20.06, close 20.37',
      },
      {
        item: 'April 20, 2020 crude',
        video: 'Spoken low of minus 42',
        record: 'Yahoo CL=F low −40.32, close −37.63; CFTC low −$40.32',
      },
      {
        item: 'March 2026 crude surge',
        video: 'Oil move of more than 20% in two weeks',
        record: 'Yahoo CL=F February 27 close 67.02 to March 13 close 98.71, +47.3%',
      },
    ],
    risks: [
      'The zone rules are withheld. A viewer who copies the visible sketch is missing the step Nill says decides where the range begins and ends.',
      'The method is discretionary. Confirmation, early exits, and the choice between a range trade and a breakout depend on his judgment, footprint, and volume profile.',
      'He says the best range setups can take two or three days. A prop evaluation with a short clock or a ban on overnight holds changes that holding period.',
      'Evening ranges are skipped because he does not watch overnight. A trader who holds the same setup overnight takes gap and news risk he is choosing to avoid.',
      'Widening a stop is the mistake in the oil story. A missing stop on crude in April 2020 left the position open through a move from the teens to −40.32.',
      'He says countertrend trades feel better to him, and that trend following is easier. A strong trend, including the March 2026 oil surge, is the condition where he says the method struggles.',
      'The 60% to 75% win rate and the profit-factor target near 2 are his figures. Contest returns do not show the path, the leverage, or the losing months inside those years.',
      'DAX, oil, and gold do not behave the same way. He says DAX fakes more often than the S&P, so the same point stop is a different trade on another market.',
      'IQ Capital challenge offers interrupt the lesson. The description says trading occurs in simulated evaluations or proprietary accounts and that losses can take all allocated capital.',
      'Standings can change until the organiser’s final audit. The December 23, 2026 lead is an interim contest result.',
    ],
    gaps: [
      {
        gap: 'The private zone rules',
        why: 'He marks ranges on the board and says the rules for drawing and resizing them are not part of the free lesson.',
      },
      {
        gap: 'A dated chart of a completed trade',
        why: 'The examples are whiteboard sketches. Entry, stop, target, market, and date are not shown on a live chart.',
      },
      {
        gap: 'The August 28, 2026 standings snapshot',
        why: 'The host says he is first at publication. The official page checked here is the December 23, 2026 interim table.',
      },
      {
        gap: 'The Corona oil ticket',
        why: 'The minus-42 story has no contract, entry, size, or cancellation fill. Public prices confirm the crash and a low of −40.32.',
      },
      {
        gap: 'A win-rate or streak log',
        why: 'The 60% to 75% win rate and the 15-loss streak are spoken. The contest pages publish percentage returns.',
      },
      {
        gap: 'The 2026 oil-pause trade list',
        why: 'He says he stopped oil after war-related losses. Those losing trades are not shown.',
      },
    ],
    notes: [
      'Views, likes, comments, and the 110K subscriber count were read from the YouTube page on Dec 25, 2026. The page showed 633,678 views, 8,255 likes, and 773 comments. The player title and video id matched the watch URL. Duration is 51:38.',
      'Chapter titles follow the video’s chapter list. The trophy stack and the whiteboard frames were checked on HD captures. The oil chapter frame checked here is the interview, and the minus-42 story is spoken.',
      'Independent checks use the World Cup Trading Championships historical standings, the current standings and recent-events tables, Yahoo CL=F daily bars, and the CFTC interim report on April 20, 2020.',
      'This workbook page reviews a public video for study.',
    ],
  },
  {
    id: 'caLSbXnkaj4',
    title:
      'The Woman Who Beat 99.6% Of Wall St: OrderFlow Is Noise! THIS Is 90% Of The Game!',
    url: 'https://www.youtube.com/watch?v=caLSbXnkaj4',
    channel: 'Titans Of Tomorrow',
    published: 'Nov 9, 2026',
    duration: '1:21:27',
    views: '651,374',
    likes: '10,140',
    comments: '1,044',
    status: 'ready',
    summary:
      'Waqar Asim interviews Linda Bradford Raschke on the full Titans Of Tomorrow episode. She treats much of the order-flow tape as noise, says the day’s direction is most of the work, and describes four profit centers, even bet size, and a preference for being all in and all out. The requested 2:42–3:23 window is host narration. The volume-spike chart test is spoken later, and the checked frames show the interview rather than a live chart.',
    verdict:
      'A long interview on process, exits, and skepticism about reading order flow. The career outline matches her public biography. The $300 million fund figure and the first-day S&P price near 285 do not match the public records checked here. No dated trade or chart example is shown.',
    stats: [
      { label: 'Title ranking claim', value: 'Beat 99.6%' },
      { label: 'Description rank', value: '17th of 4,500' },
      { label: 'Spoken fund size', value: '$300 million' },
      { label: '2014 AUM estimate', value: '$145 million' },
      { label: 'S&P futures start', value: 'Apr 21, 1982' },
      { label: 'Trailing stop, her figure', value: 'Optimal about 15%' },
    ],
    chapters: [
      {
        time: '0:00',
        title: 'Introduction – The Market Wizard Who’s Traded the S&P Since Day One',
        detail: 'Fund claims, order-flow clip, and the volume-spike teaser',
      },
      {
        time: '3:22',
        title: 'Why the Best Funds Hold Trades Under 24 Hours',
        detail: 'Short holding periods, trend-following capital needs, one-bar edge',
      },
      {
        time: '8:21',
        title: 'Can You Really See What Big Money Is Doing?',
        detail: 'Disguised size, nimble execution, and the two-watches line',
      },
      {
        time: '14:22',
        title: 'Why Order Flow Is a Misguided Game',
        detail: 'Time-of-day volume, then the volume-spike test',
      },
      {
        time: '20:31',
        title: 'Can Retail Traders Beat the Algos?',
        detail: 'Liquidity, opportunistic trading, and getting the day’s direction right',
      },
      {
        time: '29:42',
        title: 'Why Trailing Stops Work Only 15% of the Time',
        detail: 'Small target, large target, trail, and time stops',
      },
      {
        time: '34:03',
        title: 'Take Profits or Trail? Why She’s All In, All Out',
        detail: 'Scaling math, and her usual all-in, all-out exit',
      },
      {
        time: '38:09',
        title: 'The 4 Profit Centers Inside Her Hedge Fund',
        detail: 'S&P day trades, overnight rhythm, swing setups, seasonal trades',
      },
      {
        time: '43:57',
        title: 'Why She Never Changes Her Bet Size',
        detail: 'Quarterly unit size, discretionary drawdown, six-loss streaks',
      },
      {
        time: '50:23',
        title: 'Stress, Meditation and 9 Years Not Knowing Her Net Worth',
        detail: 'Homework the night before, fewer distractions, temperament',
      },
      {
        time: '55:43',
        title: 'Why She’s Never Made a Trade Off Intuition',
        detail: 'Signals and patterns, separate from a gut trade',
      },
      {
        time: '1:00:21',
        title: 'How to Trade in a Flow State',
        detail: 'Pattern recognition, paper trading, and process',
      },
      {
        time: '1:07:44',
        title: 'Breakout or Fakeout? How to Tell',
        detail: 'Excursion, range and coil breakouts, printed charts after the close',
      },
      {
        time: '1:12:35',
        title: 'Why She Shut Her Fund and Started Building AI',
        detail: 'Business load, retirement from fund management, AI experiments',
      },
      {
        time: '1:16:40',
        title: 'AI, the Future and How to Last 40+ Years',
        detail: 'Tools, health, energy, and staying with the work',
      },
    ],
    overview: [
      'This report uses the full episode at caLSbXnkaj4. The player duration is 1:21:27. The earlier clip link is a separate upload and is not this workbook entry.',
      'The opening narration says she has day-traded the S&P since the contract was born and ran a $300 million fund whose five-year returns beat 99.7% of hedge funds. The title says 99.6%. The description says BarclayHedge ranked the fund 17th out of 4,500 for five-year performance.',
      'From 2:42 to 3:23 the full episode shows the host talking. At 2:42 he is in the studio. At 3:03 a caption reads “I’m trying to basically understand.” At 3:23 he is at the desk and the next chapter is about to start. Those frames contain no price chart.',
      'The volume-spike test is introduced in the cold open around 1:06, over a drawn triangle and the caption “intraday volume spike,” and she explains it again around 17:56. The 18:15 frame is Raschke speaking. She tells viewers to find an intraday volume spike, drop to a 5-minute chart and then a 1-minute chart, and see where the volume printed. She says about 80% of the time it sits on a prior intraday swing high or swing low.',
      'She calls a pure order-flow read a misguided game for a small trader. Large players can split orders across accounts and firms. Volume also jumps at the open, at the cash open, into the close, and around news, so a raw burst is hard to normalize. Her substitute is price: three bars in one direction on a 5-minute chart already show the imbalance.',
      'Her departure point is the day’s direction. She says getting a low-to-high day or a high-to-low day right is 90% of the game. Initial trade location then sets the risk. She likes breakouts and range expansion off a session opening.',
      'On exits, she says a trailing stop is the optimal choice only about 15% of the time. Most of the time she wants a small target or a larger target. She is usually all in and all out. If the technical reason is enough to reduce the trade, she says it is enough to exit the whole trade.',
      'She describes four profit centers: S&P day trading of one to three trades, looking for one or two swings of about 60 to 90 minutes; an overnight or Taylor-rhythm hold into the next day; a higher-timeframe swing after a pullback; and an occasional seasonal or discretionary position. She says the leading center changes from quarter to quarter.',
      'Unit size is recalculated at the start of each quarter from the average dollar range, so one corn unit and one S&P unit risk a similar dollar amount. She wants an even bet size. For a discretionary trader in a drawdown, she says size should come down. For a trading system, she says cutting size in the drawdown can miss the recovery. She treats six losses in a row as something the size must already allow for, even at a high win rate.',
      'She says she has never made a trade off intuition. A trade needs a signal or a pattern. She retired from CTA and CPO work around 2015, still trades her own account, and says she is experimenting with AI tools. Affiliate segments for prop firms and a trading journal interrupt the episode. The description says the episode is education and entertainment, not financial advice.',
    ],
    strategyDefinition:
      'A discretionary short-term process built around the day’s direction. Decide whether the session is more likely to run low to high or high to low, then choose the entry location and the risk. Use order flow as a secondary read, and treat unexplained volume spikes as possible algorithm activity at a prior swing high or low. Prefer a planned target over a trail, and usually exit the whole position at once. Keep bet size even, reset the unit each quarter from average dollar range, and cut size if discretionary trading is in a drawdown. The episode describes this process and does not show a dated entry, stop, or chart.',
    strategySteps: [
      {
        title: 'Start with the day type',
        body: 'She says the first job is the main idea of the day: higher or lower. Trade location comes after that. A correct direction with a poor location still leaves the risk too wide, and a precise entry cannot rescue the wrong day type.',
        rows: [
          { label: 'First question', value: 'Low-to-high day or high-to-low day' },
          { label: 'Her weight', value: 'About 90% of the game' },
          { label: 'Then', value: 'Initial trade location and risk' },
        ],
      },
      {
        title: 'Treat raw order flow as noisy',
        body: 'She says the largest participants disguise their activity, and that small algorithms create bursts that last seconds to hours. Volume also has a clock: heavier at session opens and the close, lighter into news and, in her example, often lighter on Monday than midweek.',
        rows: [
          { label: 'Problem', value: 'Disguised size and algo noise' },
          { label: 'Clock', value: 'Open, cash open, close, news, weekday' },
          { label: 'Price clue', value: 'Three 5-minute bars in one direction' },
        ],
      },
      {
        title: 'Run the volume-spike test',
        body: 'When an intraday volume spike appears, she says to inspect the 5-minute chart and then the 1-minute chart. Her claim is that about 80% of those spikes print on a previous intraday swing high or swing low, where breakout algorithms often trigger. She says the same algorithms can flip flat quickly, so reacting late to the spike is dangerous.',
        rows: [
          { label: 'Trigger', value: 'Intraday volume spike' },
          { label: 'Charts', value: '5-minute, then 1-minute' },
          { label: 'Her hit rate', value: 'About 80% at a prior swing' },
          { label: 'On screen', value: 'Spoken test; no live chart in the checked frames' },
        ],
      },
      {
        title: 'Choose the profit center',
        body: 'S&P day trading is one to three trades, aiming at one or two swings of roughly 60 to 90 minutes. A second book holds a profitable day trade into the next session, using the Taylor rhythm of a high-to-low day followed by a low-to-high day. A third book is a higher-timeframe pullback with a lower-timeframe loss of momentum. A fourth is an occasional seasonal or discretionary position.',
        rows: [
          { label: 'Center 1', value: 'S&P day trade, 1 to 3 trades' },
          { label: 'Center 2', value: 'Overnight or next-day rhythm' },
          { label: 'Center 3', value: 'Higher-timeframe swing after a pullback' },
          { label: 'Center 4', value: 'Seasonal or discretionary position' },
        ],
      },
      {
        title: 'Plan the exit before the trail',
        body: 'She lists a small target, a larger target, a trailing stop, and a time stop. Her research comment is that a trail is optimal about 15% of the time. Springs and traps, where price flushes a level and reverses, are one place she says a trail can fit. She usually exits all at once.',
        rows: [
          { label: 'Small target', value: 'About half an ATR' },
          { label: 'Large target', value: 'About three ATRs, or a deviation measure' },
          { label: 'Trail', value: 'Optimal about 15% of the time' },
          { label: 'Usual exit', value: 'All in, all out' },
        ],
      },
      {
        title: 'Keep the bet even',
        body: 'At the start of each quarter she sets unit size from average dollar range. A market with a much smaller daily dollar range can carry more contracts than one S&P unit. She does not want conviction to change the size. After a discretionary drawdown, she cuts size until she knows whether the problem is fatigue, a regime change, or sloppy execution.',
        rows: [
          { label: 'Reset', value: 'Start of each quarter' },
          { label: 'Basis', value: 'Average dollar range' },
          { label: 'Discretionary drawdown', value: 'Cut size and review' },
          { label: 'Streak allowance', value: 'Six losses in a row can happen' },
        ],
      },
      {
        title: 'Review the breakout after the close',
        body: 'She suggests printing the day’s charts and marking entries and exits after the fact. The review asks whether the trade was a real breakout from a range, coil, or high-volume area, or a flush that reversed. She also looks at how far price moved against a good entry, so the stop has a measured distance.',
        rows: [
          { label: 'Review', value: 'Printed charts after the close' },
          { label: 'Breakout source', value: 'Range, coil, channel, or swing pattern' },
          { label: 'Stop study', value: 'How far a good trade went against the entry' },
        ],
      },
    ],
    tradeExample: [
      {
        stage: 'Requested window',
        action: 'Inspect the full episode from 2:42 to 3:23',
        example:
          'On caLSbXnkaj4 those frames are the host’s introduction. He talks about algorithms, order flow, and short holding periods. The 2:42, 3:03, and 3:23 frames show the studio interview. No chart, price, or order is on screen.',
      },
      {
        stage: 'Chart test',
        action: 'Find the volume-spike discussion later in the episode',
        example:
          'The cold open near 1:06 shows a drawn triangle and the words “intraday volume spike.” Around 17:56 she describes the test: after a spike, open a 5-minute chart and a 1-minute chart and locate the volume. The 18:15 frame is Raschke at the table. The episode does not display the gold, crude, bond, currency, index, or copper chart she names.',
      },
      {
        stage: 'Day-trade sketch',
        action: 'Use her spoken S&P routine as the example',
        example:
          'Profit center one is one to three S&P trades, looking for one of the two or three swings she says often last 60 to 90 minutes. She starts from the day’s direction, then the entry location. No date, contract, entry price, or exit price is given.',
      },
      {
        stage: 'First-day memory',
        action: 'Compare her first S&P order with the public launch record',
        example:
          'She says she called the floor from the Pacific Coast Stock Exchange, thinks the price may have been about 285, recalls nickel ticks, and thinks she made about 80 cents. Cannon Trading, citing the April 22, 1982 New York Times, says S&P futures opened at 116.35 on April 21, 1982. The cash index that day is reported near 116. Her 285 figure does not match that launch area. The 80-cent result stays her recollection.',
      },
      {
        stage: 'Record check',
        action: 'Separate the biography from the performance math',
        example:
          'Her biography says she began as an options market maker in 1981, registered as a CTA in 1992, and retired as a CTA and CPO in 2015. The 17th-of-4,500 ranking is repeated on that biography. A rank of 17 out of 4,500 is about 99.6% of the list behind that fund, which matches the title more closely than the opening line of 99.7%. The original Barclay table was not recovered. Traders Magazine in 2014 estimated peak assets near $145 million. The $300 million figure is the host’s.',
      },
    ],
    factChecks: [
      {
        claim: 'She has traded S&P futures since the first listing day',
        check:
          'S&P 500 futures began trading at the CME on April 21, 1982. Her official biography says she started in 1981 as an options market maker on the Pacific Coast Stock Exchange and the Philadelphia Stock Exchange. A first-day S&P order is her account, and it fits a career that had already started on the options floor. The first-day fill itself is not in a public ticket.',
        status: 'partial',
      },
      {
        claim: 'The first S&P futures price may have been about 285, in nickels',
        check:
          'Cannon Trading, citing the New York Times of April 22, 1982, says the contract opened at 116.35, with a 1.5-point range and almost 4,000 contracts. Benzinga reports the cash S&P 500 at 115.72 that day. She hedges the 285 figure with “I don’t even remember” and “maybe.” A price near 285 does not match the 1982 index area near 116. The nickel tick is closer to the old contract’s twentieth-of-a-point increment, which Cannon says later moved to tenths. The price recollection conflicts with the launch record.',
        status: 'conflict',
      },
      {
        claim: 'She started in 1981 as a floor options market maker and appeared in The New Market Wizards',
        check:
          'Her biography and the CMT Association profile say she began in 1981 making markets in options and later became a CTA in 1992. Both say Jack Schwager recognized her early work in the Market Wizards series. The New Market Wizards is the 1992 volume of that series. The description’s career start matches those profiles.',
        status: 'confirmed',
      },
      {
        claim: 'Street Smarts, Turtle Soup, and the Holy Grail are her published setups',
        check:
          'The description says she co-wrote Street Smarts with Larry Connors and that the book is the source of the Turtle Soup and Holy Grail setups. The host’s spoken introduction uses those setup names. The captions render Turtle Soup as “total soup.” The published book title and the two setup names are the ones used in the description.',
        status: 'confirmed',
      },
      {
        claim: 'A hedge fund she ran beat 99.6% of Wall Street, or 99.7% of hedge funds',
        check:
          'The description says BarclayHedge ranked the fund 17th out of 4,500 for five-year performance. If that list has 4,500 funds, 17th place sits ahead of 4,483 funds, which is 99.62%. That arithmetic matches the title’s 99.6%. The opening narration says 99.7%, which would be a slightly better rank than 17th. Her biography repeats the 17th-of-4,500 ranking and does not attach the original dated Barclay table, the fund class, or the exact window. The percentage is consistent with the ranking the description gives. The underlying ranking table was not independently opened here.',
        status: 'partial',
      },
      {
        claim: 'She ran a $300 million fund',
        check:
          'The $300 million figure is in the host’s opening narration. Traders Magazine on November 25, 2014, estimated that LBR Group had about $145 million in assets at its height. A later review of public filings cites IASG strategy assets peaking near $52.98 million and Granat Fund sales of about $66 million. Those measures are different objects, and none of the checked figures is $300 million. The spoken fund size is above the published estimates.',
        status: 'overstated',
      },
      {
        claim: 'She retired as a CTA and CPO around 2015 and still trades her own account',
        check:
          'Her biography says she retired as a CTA and CPO in 2015 and continues to trade for her own account. In the interview she calls the later period retirement from fund management and says she never intends to stop trading. The registration end dates reported from NFA records fall in February and April 2015.',
        status: 'confirmed',
      },
      {
        claim: 'An intraday volume spike is on a prior swing high or low about 80% of the time',
        check:
          'This is her estimate, offered as a test the viewer can run. The checked frames show the conversation and a drawn triangle in the cold open. No sample of spikes, market, or dates is counted on screen.',
        status: 'self-reported',
      },
      {
        claim: 'Getting the day’s direction right is 90% of the game',
        check:
          'She states this as her own weighting. The episode shows no study that assigns 90% of results to the day-type call and 10% to entry and exit.',
        status: 'self-reported',
      },
      {
        claim: 'A trailing stop is the optimal exit only about 15% of the time',
        check:
          'She says her research and modeling produced that share, and that a small target or a larger target is more often the better exit. The episode shows no table of those tests.',
        status: 'self-reported',
      },
      {
        claim: 'The most profitable traders hold trades for less than a day',
        check:
          'The host’s introduction makes the broad claim. Raschke’s reply names short-term examples, including Renaissance’s Medallion Fund, Monroe Trout, and Toby Crabel, and she contrasts them with longer-term trend followers. That is a set of examples. It is not a ranking of the most profitable traders.',
        status: 'partial',
      },
      {
        claim: 'The 2:42–3:23 window is the chart example',
        check:
          'On the full episode, 2:42 through 3:23 is host narration and studio footage. The volume-spike chart test is spoken in the cold open and again near 18:00. Those later frames also show the interview. The chart work is described for the viewer to do, and a live chart is not shown in the frames checked here.',
        status: 'conflict',
      },
    ],
    marketTable: [
      {
        item: 'Episode identity',
        video: 'Full podcast, Titans Of Tomorrow',
        record: 'Watch page video id caLSbXnkaj4, duration 1:21:27, published Nov 9, 2026 Pacific time',
      },
      {
        item: '2:42–3:23 window',
        video: 'Chart example requested on the earlier clip link',
        record: 'Full-episode frames show the host speaking; no chart is visible',
      },
      {
        item: 'Volume-spike segment',
        video: 'Drop to 5-minute and 1-minute charts after a spike',
        record: 'Spoken near 1:06 and 17:56; 18:15 frame is the interview',
      },
      {
        item: 'S&P futures launch',
        video: 'Day-traded the S&P since the contract was born',
        record: 'CME listing date April 21, 1982',
      },
      {
        item: 'First-day futures price',
        video: 'Her recollection, maybe about 285',
        record: 'Cannon Trading: opening price 116.35; cash index reports near 116',
      },
      {
        item: 'Five-year ranking',
        video: 'Title 99.6%; opening line 99.7%; description 17th of 4,500',
        record: '17th of 4,500 equals 99.62% of that list behind the fund',
      },
      {
        item: 'Fund assets',
        video: 'Opening line: $300 million fund',
        record: 'Traders Magazine, Nov 25, 2014: estimated peak about $145 million',
      },
      {
        item: 'CTA and CPO retirement',
        video: 'She describes the later years as retirement from the fund business',
        record: 'Her biography: CTA and CPO retirement in 2015; she still trades her own account',
      },
    ],
    risks: [
      'The episode is an interview. The volume-spike test, the 90% day-type claim, and the 15% trailing-stop figure are spoken rules and estimates, without a trade log.',
      'Order-flow skepticism is her conclusion for her own process. A trader who uses depth, footprint, or tape is using a different process from the one she describes.',
      'Day trading S&P futures uses leverage. A wrong day-type call can lose the planned risk quickly, and a gap can fill beyond that risk.',
      'She says six losses in a row can happen even with a high win rate. Size that ignores that streak can force a stop-out of the account before the next winner.',
      'Cutting size after a discretionary drawdown and holding size through a system drawdown are opposite responses. Using the wrong one for the method changes the recovery.',
      'All-in, all-out exits avoid partial-profit habits. They also give up the chance to reduce risk if the trade is only partly working.',
      'Even bet size from average dollar range still depends on the contract and the account. A unit that was reasonable for a fund can be too large for a small account.',
      'The first-day profit of about 80 cents and the old tick-based tape reads are memories of a market structure that has changed. She says the old tick method no longer works the same way.',
      'Affiliate segments promote prop evaluations and a trading journal. Those products have their own fees, rules, and loss limits.',
      'The description says the episode is education and entertainment, and that trading can produce substantial losses.',
    ],
    gaps: [
      {
        gap: 'A live chart of the volume-spike test',
        why: 'She describes the 5-minute and 1-minute check. The frames at 2:42–3:23 and at the later explanation show the interview, and the cold open uses a drawn triangle.',
      },
      {
        gap: 'The original BarclayHedge ranking table',
        why: 'The 17th-of-4,500 line is repeated on her biography and in the description. The dated table, fund class, and fee basis were not recovered.',
      },
      {
        gap: 'An audited peak asset figure',
        why: 'The host says $300 million. The checked public estimate is about $145 million, and other filings measure smaller strategy or sales figures.',
      },
      {
        gap: 'The first-day S&P ticket',
        why: 'She recalls a possible price near 285 and about 80 cents of profit. The public launch price is near 116, and no fill record was shown.',
      },
      {
        gap: 'The trailing-stop study',
        why: 'The 15% figure is attributed to her modeling. The episode does not show the markets, years, or exit definitions behind it.',
      },
      {
        gap: 'A dated S&P day trade',
        why: 'The profit-center description has no entry time, stop, or exit from a specific session.',
      },
    ],
    notes: [
      'Views, likes, comments, and the 270K subscriber count were read from the YouTube page on Dec 25, 2026. The page showed 651,374 views, 10,140 likes, and 1,044 comments. The player title and video id matched the watch URL. Duration is 1:21:27.',
      'The analysis uses the full episode caLSbXnkaj4. Frames were checked at 1:10, 2:42, 3:03, 3:23, 18:15, and 40:55. Chapter titles follow the video’s chapter list.',
      'Independent checks use Raschke’s biography, the CMT Association profile, Traders Magazine of November 25, 2014, Cannon Trading’s note on the April 21, 1982 launch, and the ranking arithmetic implied by 17th place out of 4,500.',
      'This workbook page reviews a public video for study.',
    ],
  },
  {
    id: '8FXbZRS4Gq4',
    title:
      'I interviewed EVERY prop firm millionaire. Here’s exactly how they did it.',
    url: 'https://www.youtube.com/watch?v=8FXbZRS4Gq4',
    channel: 'Waqar Asim',
    published: 'Jan 25, 2026',
    duration: '32:17',
    views: '203,888',
    likes: '6,838',
    comments: '369',
    status: 'ready',
    summary:
      'Waqar Asim says he interviewed every prop trader with more than $1 million in payouts, and that none of them used a slow personal-capital style on funded accounts. He then teaches a revolving-door plan: stagger $100,000 accounts, lock a payout at 3%, drop weak accounts, and keep a pipeline of evaluations. The video also promotes his trading program and affiliate discounts at FundedNext and Alpha Capital.',
    verdict:
      'A clear account-cycling lesson with diagrams. The millionaire interviews, the $200,000–$400,000 evaluation spend, and the fee-to-payout ratios are his own report. No payout ledger or named interview record is shown. The closing risk line also conflicts with the earlier rule that high risk belongs only in evaluations.',
    stats: [
      { label: 'Claimed interview set', value: 'Every $1M+ payout trader' },
      { label: 'Claimed eval spend', value: '$200k–$400k' },
      { label: 'Older fee-to-payout ratio', value: 'About 1:10' },
      { label: 'Later ratio, his figure', value: 'About 3x–4x' },
      { label: 'Payout lock', value: '3% on the account' },
      { label: 'Example net', value: '$2,500 after a $500 fee' },
    ],
    chapters: [
      {
        time: '0:00',
        title: 'Why Most Prop Traders Fail After Getting Funded',
        detail: 'Personal equity curves versus the prop-firm game',
      },
      {
        time: '6:42',
        title: 'The $1M Funding Sweet Spot & Choosing the Right Prop Firms',
        detail: 'Funding size, firm shortlist, and affiliate discounts',
      },
      {
        time: '13:05',
        title: 'The Biggest Mistake: Trading All Accounts at the Same Time',
        detail: 'Copy-trading the full allocation after funding',
      },
      {
        time: '19:30',
        title: 'The Revolving Door Strategy (Step-by-Step Breakdown)',
        detail: 'Weekly starts, 3% payout lock, and account recycling',
      },
      {
        time: '27:10',
        title: 'Scaling, Recycling Accounts & Playing the Prop Firm Game Long-Term',
        detail: 'Reinvest payouts, keep a phase-2 pipeline, and risk split',
      },
    ],
    overview: [
      'The video opens with equity curves for personal capital. A scalper’s curve is drawn as steady, with about 1% risk and about 3% reward. A swing curve is slower, with long flat stretches. A selective A+ curve has rare large winners. He says all three can finish a year positive, and that they suit a trader using personal money.',
      'He then says prop firms invite traders to treat a funded account like personal capital, with drawdown limits and a profit split. His claim is that most traders lose, keep buying evaluations, and make the firm more from fees than the trader makes from payouts. He says even a break-even or losing trader can still collect payouts by revolving accounts.',
      'He says he spoke with traders who made $1 million in a single payout, $2 million in lifetime payouts, or $1 million in a year. The anecdotes include a long losing stretch followed by a $1 million payout year, a 20-year-old with a million-dollar payout, $5 million of funding before bans, and a trader who grew $10,000 of personal capital to $200,000 and lost it in two weeks. The captions say one trader had been trading for 80 years, which does not fit the rest of that sentence.',
      'He says every trader he spoke with who passed $1 million in payouts spent $200,000 to $400,000 on evaluations. He puts the older fee-to-payout ratio near 1:10 in 2023 and 2024, and the later ratio nearer 3x or 4x after rule changes and payout denials. He says the current funding range he sees is about $500,000 to $2 million, with about $1 million as the sweet spot and max allocation at three firms.',
      'The firm shortlist is FundedNext, Alpha Capital, FTMO, Funding Pips, and The5ers. The description carries FundedNext and Alpha Capital discount links and codes. He says he has relationships with prop-firm owners and negotiated those discounts. The description says the video is education and entertainment, not financial advice.',
    ],
    strategyDefinition:
      'Treat funded prop accounts as a cycling game rather than one account held for a long personal-capital curve. Start $100,000 accounts on weekly intervals, trade each account for four weeks and rest it for one week, and request a payout when an account reaches 3%. Drop accounts that fall into a losing stretch and replace them from a pipeline of evaluations that are close to passing. Reinvest early payouts into more evaluations until the account purchases are paid from payouts. Use high risk only while passing evaluations, and keep funded risk smaller. The video presents this as the method of the large payout traders he interviewed, and it shows diagrams rather than a payout ledger.',
    strategySteps: [
      {
        title: 'Separate the personal curve from the prop game',
        body: 'He says a personal account should aim for controlled losses and a stable curve. On a prop account he says the goal is to catch short winning stretches, lock a payout, and discard accounts that enter a losing stretch. He says a trader without a proven edge should not copy the slow style the firm’s rules seem to encourage.',
        rows: [
          { label: 'Personal aim', value: 'Stable curve, controlled losses' },
          { label: 'Prop aim', value: 'Lock short winning stretches' },
          { label: 'His win-rate sketch', value: 'About 40% to 50%' },
        ],
      },
      {
        title: 'Cap the live funding and pick established firms',
        body: 'He says about $1 million of funding is enough, and that more funding adds logistics. He recommends max allocation at three firms from a five-firm list. He also warns against newer, cheaper firms that he says are more likely to deny payouts. The description’s discount links cover two of the firms he names.',
        rows: [
          { label: 'Sweet spot', value: 'About $1 million funded' },
          { label: 'Allocation', value: 'Max at three firms' },
          { label: 'Named firms', value: 'FundedNext, Alpha Capital, FTMO, Funding Pips, The5ers' },
        ],
      },
      {
        title: 'Stagger the accounts',
        body: 'The diagram uses five $100,000 accounts started one week apart. Each account trades for four weeks and then sits out for one week. Once the cycle is running, he says live funding floats between about $300,000 and $500,000. A more conservative version uses two weeks off and stays at or below $400,000.',
        rows: [
          { label: 'Account size', value: '$100,000' },
          { label: 'Start spacing', value: 'One new account each week' },
          { label: 'On / off', value: 'Four weeks on, one week off' },
        ],
      },
      {
        title: 'Lock 3% and recycle weak accounts',
        body: 'When an account reaches 3%, he says to take the payout and take that account offline for a while. Accounts in a losing stretch can be dropped. He wants another $500,000 of evaluations sitting about 1% from passing phase 2, so a fresh funded account can enter on the next winning stretch. His example spends $500 on an evaluation and treats a $3,000 payout as $2,500 net.',
        rows: [
          { label: 'Payout trigger', value: '3% on the account' },
          { label: 'Backup pipeline', value: 'About $500,000 near passing' },
          { label: 'Example fee and payout', value: '$500 fee, $3,000 at 3%' },
        ],
      },
      {
        title: 'Pass evaluations quickly, then change the risk',
        body: 'He says the large payout traders risk about 4% to 4.5% on one evaluation trade so a phase can pass in one or two trades. Early payouts are reinvested into more evaluations. The closing line says to use 1% risk on the live account and high risk in evaluations, then immediately says high risk on the funded account. The earlier section says the 4% to 4.5% risk is only for evaluations.',
        rows: [
          { label: 'Evaluation risk, spoken', value: 'About 4% to 4.5% per trade' },
          { label: 'Earlier funded rule', value: 'High risk only in evaluations' },
          { label: 'Closing line', value: '1% on live, then high risk on funded' },
        ],
      },
    ],
    tradeExample: [
      {
        stage: 'Setup',
        action: 'Draw five staggered $100,000 accounts',
        example:
          'The revolving-door diagram uses five rows, one for each $100,000 account, started a week apart. The 1:10 frame shows that timeline beside him. Total planned funding is $500,000.',
      },
      {
        stage: 'Entry',
        action: 'Trade only the accounts that are in their on-weeks',
        example:
          'Week 1 trades $100,000, week 2 trades $200,000, and the live total later floats between about $300,000 and $500,000. He contrasts this with copy-trading all $500,000 at once.',
      },
      {
        stage: 'Hold',
        action: 'Stay with the winning stretch only until 3%',
        example:
          'He says a 3% run is the payout point. He advises against holding for 5% or 10%, because the account can give the gain back or fail before the larger payout.',
      },
      {
        stage: 'Exit',
        action: 'Take the payout and rest the account',
        example:
          'At 3%, the accounts that reached the threshold go offline. In his $100,000 example, 3% is $3,000. He then subtracts a $500 evaluation cost and calls the result $2,500.',
      },
      {
        stage: 'Loss',
        action: 'Drop the weak account and bring in a backup',
        example:
          'If an account is in drawdown, he says to discard it and activate an evaluation that is about 1% from passing. The lost fee is the $500 in his example. The replacement account is meant to catch the next winning stretch from a fresh start.',
      },
    ],
    factChecks: [
      {
        claim: 'He interviewed every prop trader with more than $1 million in payouts',
        check:
          'The opening line and the title make this claim. The video names no interview list, dates, or payout records for that set. The anecdotes are spoken examples. The claim stays with his own account of those conversations.',
        status: 'self-reported',
      },
      {
        claim: 'None of those traders succeeded with a conservative long-term prop strategy',
        check:
          'He says every large payout trader he spoke with used aggressive prop-specific rules, and a different system on personal capital. No comparison table of those traders’ methods is shown.',
        status: 'self-reported',
      },
      {
        claim: 'Every million-dollar payout trader spent $200,000 to $400,000 on evaluations',
        check:
          'He states this as a finding from the interviews, and he later says the same traders bought multiple six figures of evaluations. No fee receipts or trader-by-trader totals appear on screen.',
        status: 'self-reported',
      },
      {
        claim: 'The fee-to-payout ratio was about 1:10, and later about 3x to 4x',
        check:
          'He places the 1:10 ratio in 2023 and 2024, and the 3x to 4x ratio in 2025 and 2026 after tighter rules. The video shows no industry fee and payout dataset behind either ratio.',
        status: 'self-reported',
      },
      {
        claim: '95% of traders lose money',
        check:
          'He uses this figure while describing why traders keep buying evaluations. The video cites no study, market, or period for the 95% figure.',
        status: 'self-reported',
      },
      {
        claim: 'A 3% payout on a $100,000 account is $3,000, and the net is $2,500 after a $500 fee',
        check:
          'Three percent of $100,000 is $3,000 of account profit. Subtracting a $500 fee leaves $2,500 only if the trader receives the full $3,000. He earlier describes a 90% profit split as part of the prop offer. Under a 90% split, the trader’s share of $3,000 would be $2,700 before the fee. The example treats the $3,000 as the amount locked in.',
        status: 'partial',
      },
      {
        claim: 'High risk belongs only in evaluations, and funded trading uses about 1%',
        check:
          'Mid-video he says the 4% to 4.5% risk is only in evaluations. The closing line says to trade the live account with 1% risk, then says high risk on the funded account and conservative risk in evaluations. Those two closing instructions reverse the earlier split.',
        status: 'conflict',
      },
      {
        claim: 'About $1 million of funding is the sweet spot, and five named firms are the ones to use',
        check:
          'The funding range and the firm list are his recommendations. The description includes paid discount links for FundedNext and Alpha Capital. No independent ranking of those firms is shown in the video.',
        status: 'self-reported',
      },
      {
        claim: 'The video is a 32-minute lesson published January 25, 2026',
        check:
          'The watch page video id matches 8FXbZRS4Gq4. Player length is 1,937 seconds, which is 32:17. The publish timestamp is January 25, 2026, Pacific time. The channel is Waqar Asim.',
        status: 'confirmed',
      },
    ],
    marketTable: [
      {
        item: 'Episode identity',
        video: 'Full lesson on Waqar Asim',
        record: 'Watch page id 8FXbZRS4Gq4, length 1,937 seconds, published Jan 25, 2026 Pacific time',
      },
      {
        item: 'Interview claim',
        video: 'Every prop trader above $1 million in payouts',
        record: 'No named list or payout ledger is shown',
      },
      {
        item: 'Evaluation spend',
        video: '$200,000 to $400,000 for each million-dollar payout trader',
        record: 'Spoken figure only; no receipts on screen',
      },
      {
        item: '3% payout math',
        video: '$3,000 payout and $2,500 net after a $500 fee',
        record: '3% of $100,000 is $3,000 of account profit before any profit split',
      },
      {
        item: 'Risk split',
        video: '4% to 4.5% in evaluations; closing line reverses live and evaluation risk',
        record: 'The two spoken risk rules do not match',
      },
      {
        item: 'Firm discounts',
        video: 'FundedNext, Alpha Capital, FTMO, Funding Pips, and The5ers',
        record: 'Description links FundedNext and Alpha Capital offers with codes TT and TOT',
      },
    ],
    risks: [
      'The revolving-door plan depends on buying many evaluations. A losing stretch can consume the fees before any payout arrives.',
      'Risk of about 4% to 4.5% on one evaluation trade can use up a daily loss limit in a single loss. One failed trade can end that evaluation.',
      'Copying the same trade across several funded accounts makes one losing day hit every live account. The stagger reduces that only while some accounts are offline.',
      'A 3% payout target still leaves the account exposed to the firm’s drawdown, consistency, and payout rules. A payout request can be delayed or denied.',
      'The $3,000 example ignores the profit split he mentions earlier. The cash received can be smaller than the account profit.',
      'Prop evaluations and funded accounts are rule-based products. Fees, resets, and failed accounts are real costs even when the trading balance is simulated.',
      'The video promotes his coaching offer and affiliate discounts. Those commercial links sit beside the firm recommendations.',
      'The closing risk instruction conflicts with the earlier rule. Following the last sentence would put the higher risk on the funded account.',
      'The description says the video is education and entertainment, and that trading can produce substantial losses.',
    ],
    gaps: [
      {
        gap: 'The interview roster',
        why: 'He says he spoke with every trader above $1 million in payouts. The video does not name that set or show the payout records.',
      },
      {
        gap: 'Fee and payout totals',
        why: 'The $200,000 to $400,000 spend and the 1:10 and 3x–4x ratios are spoken. No spreadsheet of fees and payouts is shown.',
      },
      {
        gap: 'A live revolving-door ledger',
        why: 'The diagram explains the cycle. No dated account list, payout dates, or failed-evaluation count is shown.',
      },
      {
        gap: 'The profit split in the $3,000 example',
        why: 'The example treats $3,000 as the locked payout. His earlier description of the prop offer includes a 90% split.',
      },
      {
        gap: 'A single closing risk rule',
        why: 'The evaluation-only high-risk rule and the final sentence give different instructions for funded risk.',
      },
    ],
    notes: [
      'Views, likes, comments, and the 160K subscriber count were read from the YouTube page on Dec 26, 2026. The page showed 203,888 views, 6,838 likes, and 369 comments. The player title and video id matched the watch URL. Length is 1,937 seconds.',
      'The analysis uses the full video. Frames were checked at 1:10 and 19:45. The 1:10 frame shows the staggered account timeline. Chapter titles follow the video’s chapter list.',
      'The 3% arithmetic uses a $100,000 account. The profit-split note uses the 90% figure he states while describing the prop offer.',
      'This workbook page reviews a public video for study.',
    ],
  },
  {
    id: 'UdOvnsSzeFc',
    title:
      '#1 Prop Firm Scalper: ICT Trader Who Made $2.5+ Million With A 40% WIN Rate',
    url: 'https://www.youtube.com/watch?v=UdOvnsSzeFc',
    channel: 'Words of Rizdom',
    published: 'Oct 8, 2026',
    duration: '1:53:10',
    views: '466,803',
    likes: '5,344',
    comments: '466',
    status: 'ready',
    summary:
      'Riz Iqbal interviews Candace Lau on the full Words of Rizdom episode. She describes an $80,000 personal crude-oil loss, a later switch to prop futures, and an ICT scalping process with a 40% to 45% win rate. The title and description credit her with more than $2.5 million in prop payouts and a record $1.1 million payout. Public notes from November 2025 describe an Apex payout of $1.17 million.',
    verdict:
      'A long interview on psychology, daily targets, and the cost of running many Apex accounts. The $1.17 million Apex payout is reported by PropTraders Weekly and repeated by Kathy Lien. The $1.1 million figure is a rounded version of that report. The #1 ranking, the record label, the $2.5 million total, and the $80,000 loss remain her account or the show’s billing.',
    stats: [
      { label: 'Spoken single payout', value: '$1.1 million' },
      { label: 'Public Apex report', value: '$1.17 million' },
      { label: 'Spoken payout total', value: 'About $2.5 million' },
      { label: 'Spoken win rate', value: '40% to 45%' },
      { label: 'Spoken Apex cost', value: '$70,000 to $80,000' },
      { label: 'Spoken funded accounts', value: 'About 360' },
    ],
    chapters: [
      {
        time: '0:00',
        title: 'Introduction',
        detail: 'Payout billing, crude-oil loss, and the $1,500 account math',
      },
      {
        time: '1:55',
        title: 'Losing $80,000 In A Single Trade',
        detail: 'Personal crude CFD loss and the move away from oil',
      },
      {
        time: '6:11',
        title: 'Transitioning From Personal Capital To Prop Firms',
        detail: 'Daily loss limits and the change from personal trading',
      },
      {
        time: '13:06',
        title: 'Discovering ICT & Learning Trading Psychology',
        detail: '2022 ICT streams, Silver Bullet, and models she dropped',
      },
      {
        time: '18:28',
        title: 'Backtesting ICT Concepts',
        detail: 'Tape reading first, then repeated backtesting',
      },
      {
        time: '21:38',
        title: 'Becoming Consistent & Scaling To A $1.1M Payout',
        detail: 'Earlier $1,000 daily target and the larger payout plan',
      },
      {
        time: '30:49',
        title: 'Planning & Executing The $1.1M Apex Payout',
        detail: 'Two NQ on a 50K account and the $1,500 daily target',
      },
      {
        time: '36:47',
        title: 'Daily Trading Targets, Win Rate & Risk Management',
        detail: '40% to 45% win rate and recovering to the daily target',
      },
      {
        time: '42:53',
        title: 'Daily Loss Limits vs Trade Limits',
        detail: 'Dollar loss limit instead of a fixed trade count',
      },
      {
        time: '46:13',
        title: 'Receiving A Record $1.1M Prop Firm Payout',
        detail: 'The payout wait and stopping the livestream near $800,000',
      },
      {
        time: '52:27',
        title: 'The True Cost Of $2.5M In Prop Firm Payouts',
        detail: 'Backup accounts, about 360 funded accounts, and $70,000 to $80,000',
      },
      {
        time: '1:05:27',
        title: 'Personal Capital vs Prop Firms',
        detail: 'Why she treats the two account types differently',
      },
      {
        time: '1:13:35',
        title: 'Long-Term Goals',
        detail: 'What she wants after the large payout period',
      },
      {
        time: '1:32:40',
        title: 'Scalping vs Swing',
        detail: 'Short holds versus longer trades',
      },
      {
        time: '1:37:39',
        title: 'Journals',
        detail: 'Reviewing repeated mistakes without only negative notes',
      },
      {
        time: '1:43:00',
        title: 'Matching Rules To Personality',
        detail: 'Fitting the daily rules to the trader',
      },
    ],
    overview: [
      'The cold open has Candace say she lost $80,000 of personal capital on one crude-oil trade, and that her average win rate is 40% to 45%. The host introduces her as the best prop firm trader in Asia with a $1.1 million single payout. The title calls her the #1 prop firm scalper. The description says she has more than $2.5 million in prop payouts, including a record $1.1 million payout.',
      'She says the crude trade was a personal CFD, with no model and no rules, and that she still avoids oil. Prop firms came later, when daily loss limits forced her to stop. She says she learned ICT from 2022 live streams, tried models such as Silver Bullet, rarely used TGIF, and kept only the models she could actually spot. Her learning order is tape reading first, then backtesting as ongoing practice.',
      'Before the large payout she says she traded a 50K account toward about $1,000 a day. After seeing other traders post large payouts, she set a plan of about $1,500 per account per day, across enough accounts that six payout cycles could reach about $1 million. For Apex she describes two NQ contracts on a 50K legacy account, aiming for $15,000 of account profit. She says a single Apex account is not worth the firm’s structure, and that she trades 20 accounts at once, with another 20 as backup.',
      'She says she stopped livestreaming when the open payout balance was around $800,000, because the pressure was hard to carry. She says the Apex run used about 360 funded accounts and cost about $70,000 to $80,000. She funded that from savings after earlier personal-capital losses, and she uses a second firm so a payout delay does not stop the trading. The episode includes sponsor segments for Alpha Futures, a trading journal, and a news letter.',
    ],
    strategyDefinition:
      'An ICT futures scalp built for prop-account rules. Learn a small set of ICT models from tape and repeated backtests, then trade the ones that fit. On the Apex plan she describes, use two NQ contracts on a 50K account, aim for about $1,500 per account per day, and stop at a personal dollar loss limit rather than a fixed trade count. Trail the stop once a trade moves in her favor. Run many accounts, keep backup evaluations, and use a second firm while a payout is pending. The episode describes this process in conversation and does not show a dated fill or a payout statement.',
    strategySteps: [
      {
        title: 'Start from the loss that ended the old trading',
        body: 'She says the $80,000 crude-oil loss happened because she had no model and no rules. After that she could not trade oil. The later process is built around a written model, a daily stop, and prop-firm limits.',
        rows: [
          { label: 'Spoken loss', value: '$80,000 personal crude CFD' },
          { label: 'What was missing', value: 'A model and rules' },
          { label: 'Later market', value: 'She says she no longer trades oil' },
        ],
      },
      {
        title: 'Keep only the ICT models she can spot',
        body: 'She treats ICT as a study of liquidity and stop orders. She learned during the 2022 streams, tested models such as Silver Bullet and breaker blocks, and set aside models such as TGIF when she could not find them reliably. A model stays only after tape reading and repeated backtests.',
        rows: [
          { label: 'Study start', value: '2022 ICT live streams' },
          { label: 'First filter', value: 'Can she spot the model on the tape' },
          { label: 'Practice', value: 'Backtest often, not one long historical pass' },
        ],
      },
      {
        title: 'Set the Apex day around a dollar target',
        body: 'For the large payout plan she says the daily job was about $1,500 per account. On Apex she describes two NQ contracts on a 50K account and a $15,000 account objective. If a morning starts with losses that are still inside the daily limit, she says she may need a larger recovery trade to finish at the $1,500 target.',
        rows: [
          { label: 'Daily target', value: 'About $1,500 per account' },
          { label: 'Apex size she describes', value: 'Two NQ on a 50K account' },
          { label: 'Account objective', value: 'About $15,000' },
        ],
      },
      {
        title: 'Use a dollar loss limit and trail the stop',
        body: 'She prefers a personal daily loss limit over a two-trade or three-trade cap. The host’s example uses a $3,000 daily limit and $1,000 of risk per trade. She says that once a trade moves in her favor she trails the stop, so a later reversal loses less than the original risk. She also says an earlier aggressive rule of two NQ and a $3,000 daily loss is one she no longer uses.',
        rows: [
          { label: 'Stop rule', value: 'Personal daily dollar limit' },
          { label: 'Win rate', value: '40% to 45%' },
          { label: 'Open-trade care', value: 'Trail the stop after the trade works' },
        ],
      },
      {
        title: 'Scale with many accounts and a backup set',
        body: 'She says Apex only makes sense for her at about 20 accounts at once. When she passes 20 evaluations, she passes 20 more as backup and pays to keep those backups. She uses two firms so a one-week or two-week payout wait does not leave her with nothing to trade. She puts the Apex campaign at about 360 funded accounts and $70,000 to $80,000 of expense.',
        rows: [
          { label: 'Live Apex set', value: 'About 20 accounts' },
          { label: 'Backup set', value: 'About 20 more' },
          { label: 'Spoken campaign cost', value: '$70,000 to $80,000' },
        ],
      },
    ],
    tradeExample: [
      {
        stage: 'Setup',
        action: 'Build the payout math before the session',
        example:
          'She says the $1 million plan was about $1,500 per account per day, not one large trade. Six payout cycles were the path she describes toward that total. The account plan she gives for Apex is two NQ on a 50K legacy account.',
      },
      {
        stage: 'Entry',
        action: 'Take the ICT model only when she can see it',
        example:
          'The episode does not replay a dated entry. She says she first checks whether she can spot the model on the tape, then keeps that model only if repeated backtests still make it readable. The host refers to the prior Chart Fanatics session for the model detail.',
      },
      {
        stage: 'Hold',
        action: 'Manage toward the daily dollar target',
        example:
          'If early trades lose but the daily loss limit is still intact, she says she may aim past the original model target to recover and still finish near $1,500. She describes that as a prop-account game plan, separate from personal-capital trading.',
      },
      {
        stage: 'Exit',
        action: 'Trail the stop and stop at the daily limit',
        example:
          'After a trade moves in her favor, she says she tightens the stop so a return to entry loses less. She stops for the day when the personal dollar loss limit is hit. The episode does not show the exit price of a specific trade.',
      },
      {
        stage: 'Loss',
        action: 'Count the evaluation cost and keep a backup set',
        example:
          'She says accounts can still fail, which is why she keeps about 20 backup accounts. Her spoken campaign cost is $70,000 to $80,000 across about 360 funded accounts. She says the payout money then funds the next set of accounts.',
      },
    ],
    factChecks: [
      {
        claim: 'She received a record $1.1 million prop-firm payout',
        check:
          'The episode and the description use $1.1 million and call it a record. PropTraders Weekly on November 10, 2025, said Apex approved and paid Candace Lau $1.17 million. Kathy Lien’s January 16, 2026 LinkedIn post says Candace withdrew a $1.17 million payout in October. The $1.1 million figure rounds that report. The same PropTraders Weekly archive describes a larger Apex payout of $2.55 million to Jadecap in April 2025, so $1.17 million is not the firm’s largest published single payout in that archive.',
        status: 'partial',
      },
      {
        claim: 'She has more than $2.5 million in prop-firm payouts',
        check:
          'The description, the host, and Candace all use about $2.5 million. She says she posted records on social media. This check did not open an Apex payout ledger or a full set of payout receipts. The total remains her report and the show’s billing.',
        status: 'self-reported',
      },
      {
        claim: 'She is the #1 prop firm scalper and the best prop trader in Asia',
        check:
          'The title uses #1, and the host uses the Asia ranking. The public notes checked here support a large Apex payout. They do not publish a ranking of prop scalpers or of Asian prop traders.',
        status: 'overstated',
      },
      {
        claim: 'She lost $80,000 of personal capital on one crude-oil trade',
        check:
          'She repeats the $80,000 personal crude CFD loss several times and says it was not a funded account. No brokerage statement for that trade is shown in the episode.',
        status: 'self-reported',
      },
      {
        claim: 'Her average win rate is 40% to 45%',
        check:
          'She states this as her own trading data and says six of ten trades can be losses. The episode shows no trade log or win-rate export.',
        status: 'self-reported',
      },
      {
        claim: 'The Apex campaign used about 360 funded accounts and cost $70,000 to $80,000',
        check:
          'She gives both figures in the cost chapter and says the money came from savings after earlier personal losses. No invoice list or account roster is shown.',
        status: 'self-reported',
      },
      {
        claim: 'The payout math is about $1,500 per account per day',
        check:
          'This is her planning figure for the large payout. The episode does not show a daily payout calendar that multiplies $1,500 by the account count. The public payout report is $1.17 million, while her planning talk uses $1 million.',
        status: 'self-reported',
      },
      {
        claim: 'The episode is the full October 8, 2026 interview',
        check:
          'The watch page video id matches UdOvnsSzeFc. Player length is 6,790 seconds, which is 1:53:10. The publish timestamp is October 8, 2026, Pacific time. The page lists Words of Rizdom and Tipsy Trader. The player readout showed 1:53:09.',
        status: 'confirmed',
      },
    ],
    marketTable: [
      {
        item: 'Episode identity',
        video: 'Full podcast on Words of Rizdom',
        record: 'Watch page id UdOvnsSzeFc, length 6,790 seconds, published Oct 8, 2026 Pacific time',
      },
      {
        item: 'Single payout',
        video: 'Record $1.1 million payout',
        record: 'PropTraders Weekly, Nov 10, 2025: Apex paid Candace Lau $1.17 million',
      },
      {
        item: 'Record label',
        video: 'Description and chapter call the $1.1 million payout a record',
        record: 'PropTraders Weekly also reports a $2.55 million Apex payout to Jadecap in April 2025',
      },
      {
        item: 'Payout total',
        video: 'More than $2.5 million',
        record: 'Spoken and written on the episode; no payout ledger opened here',
      },
      {
        item: 'Campaign cost',
        video: 'About 360 funded accounts and $70,000 to $80,000',
        record: 'Spoken in the cost chapter; no invoices shown',
      },
      {
        item: 'Win rate',
        video: '40% to 45%',
        record: 'Her figure; no trade log on screen',
      },
      {
        item: 'Crude-oil loss',
        video: '$80,000 of personal capital',
        record: 'Spoken only; no statement shown',
      },
    ],
    risks: [
      'A 40% to 45% win rate means losing streaks are normal in the way she describes the method. A daily loss limit has to be large enough for those streaks and small enough to protect the account.',
      'Trading about 20 Apex accounts at once multiplies one bad session across the whole set. Backup accounts reduce downtime and add monthly fees.',
      'Her recovery example can widen the day’s objective after early losses. That is a different risk from the original model target.',
      'Two NQ contracts on a 50K account can reach a drawdown quickly. She says she later stopped using the more aggressive version of that size.',
      'A large displayed payout balance can sit unpaid for more than one cycle. She says she stopped livestreaming when that open balance was around $800,000.',
      'The $70,000 to $80,000 cost is her figure for one campaign. Failed evaluations and backup fees can rise if the pass rate falls.',
      'The episode includes affiliate offers for a futures evaluation, a journal, and a news letter. Those products have their own costs and rules.',
      'The crude-oil loss is a personal-capital example. A prop account has a fee and a rule breach instead of that same cash loss, and the evaluation can still be lost.',
      'The description says the episode is educational and not trading advice.',
    ],
    gaps: [
      {
        gap: 'The Apex payout statement',
        why: 'The episode and secondary reports describe a payout above $1 million. The episode does not show the Apex approval or the bank credit.',
      },
      {
        gap: 'The $2.5 million payout total',
        why: 'She says the records were posted on social media. This check did not reconcile a full payout list to $2.5 million.',
      },
      {
        gap: 'A dated NQ scalp',
        why: 'The daily target, contract count, and trail rule are spoken. No entry time, stop, or exit from one session is shown.',
      },
      {
        gap: 'The win-rate sample',
        why: 'The 40% to 45% figure has no trade count, market, or date range in the episode.',
      },
      {
        gap: 'The ranking behind #1',
        why: 'The title and the host rank her first or best in Asia. No ranking source is given.',
      },
    ],
    notes: [
      'Views, likes, comments, and the 617K subscriber count were read from the YouTube page on Dec 26, 2026. The page showed 466,803 views, 5,344 likes, and 466 comments. The player title and video id matched the watch URL. Length is 6,790 seconds. The collapsed header lists Words of Rizdom and Tipsy Trader.',
      'The analysis uses the full episode. Chapter titles follow the video’s chapter list. The strategy notes use the spoken Apex plan, the ICT study order, and the cost chapter.',
      'Independent checks use PropTraders Weekly of November 10, 2025, the same site’s April 28, 2025 note on a $2.55 million Apex payout, and Kathy Lien’s January 16, 2026 post.',
      'This workbook page reviews a public video for study.',
    ],
  },
  {
    id: 'aBRTH2gVYeY',
    title: '$280 to $500K Day Trader Reveals His Small Cap Trading Strategy',
    url: 'https://www.youtube.com/watch?v=aBRTH2gVYeY',
    channel: 'Humbled Trader',
    published: 'Dec 19, 2026',
    duration: '52:06',
    views: '223,122',
    likes: '2,215',
    comments: '201',
    status: 'ready',
    summary:
      'Shay from Humbled Trader interviews YC of Chill Trading on the full podcast. He describes small-cap momentum trading, mostly long, with premarket entries, halt trading, and a switch from long to short. The title uses the 2025 challenge from $280 to about $500,000. Official contest boards show Y. Chiu first in the 2025 stock division through August, and the year-end board does not list him.',
    verdict:
      'The contest leads through August 2025 are on the official standings, and the Kinfo profile is marked verified. The Kinfo profit series peaks near $499,000 in November 2025, close to the claimed finish and short of the $503,247 figure on his site. The GLTO clip is stamped September 23, 2025, and the prices on that screen sit above the public GLTO prints for that morning. The host’s opening line about $1,300 into seven figures does not match the two challenge finishes described later.',
    stats: [
      { label: '2025 challenge start', value: 'About $280' },
      { label: 'Site finish', value: '$503,247' },
      { label: 'Kinfo profit peak', value: 'About $499,173' },
      { label: 'June 2025 contest lead', value: '+299.7%' },
      { label: 'August 2025 contest lead', value: '+635.1%' },
      { label: '2025 year-end winner', value: 'Martin Luk, +969.8%' },
    ],
    chapters: [
      {
        time: '0:00',
        title: 'How YC turned $280 into $500K',
        detail: 'Challenge origin, luck versus skill, and whether beginners can copy it',
      },
      {
        time: '1:41',
        title: 'Can beginners replicate his small account challenge?',
        detail: 'Experience, skill, and the role of market conditions',
      },
      {
        time: '5:08',
        title: 'Becoming a full-time day trader without a 9-to-5',
        detail: 'Starting capital, early refunds, and the first profitable stretch',
      },
      {
        time: '9:27',
        title: 'Why trade small cap stocks?',
        detail: 'Larger percentage moves, level 2, and no overnight holds',
      },
      {
        time: '11:56',
        title: 'Trading small account challenges explained',
        detail: 'The 2020 and 2025 challenges and why he ran them',
      },
      {
        time: '14:16',
        title: 'The biggest misconceptions about small accounts',
        detail: 'Leverage, volatility, and the sponsor segment',
      },
      {
        time: '16:54',
        title: 'Verifying trading profits with Kinfo',
        detail: 'Why he publishes a broker-linked record',
      },
      {
        time: '18:59',
        title: 'YC’s long and short trading strategies',
        detail: 'About 70% to 80% long, and shorts after the first reversal',
      },
      {
        time: '20:19',
        title: 'Stock scanner settings and premarket routine',
        detail: 'Gappers, volume, float, news, and halt scans',
      },
      {
        time: '22:46',
        title: 'How to identify trapped short sellers',
        detail: 'Entering just before clustered stop levels',
      },
      {
        time: '24:17',
        title: 'Live trading breakdown: Short squeeze strategy',
        detail: 'GLTO premarket long, adds, and a sale near 6.67 to 6.70',
      },
      {
        time: '28:38',
        title: 'Live trading breakdown: Trading volatility halts',
        detail: 'PAVS dip buys after upside halts',
      },
      {
        time: '38:28',
        title: 'Switching from long to short and managing risk',
        detail: 'Hidden seller, downside halt, and the short',
      },
      {
        time: '42:31',
        title: 'Adapting to changing market conditions',
        detail: 'Gap size, locate fees, and time off when momentum cools',
      },
      {
        time: '45:07',
        title: 'US Investing Championship controversy',
        detail: 'June entry, later removal, and his account of the dispute',
      },
      {
        time: '48:54',
        title: 'Financial freedom and the trading lifestyle',
        detail: 'Shorter sessions and trading from Asia',
      },
      {
        time: '51:14',
        title: 'Advice for beginner day traders',
        detail: 'Start earlier, and keep the hard parts of the learning',
      },
    ],
    overview: [
      'The host’s introduction says YC turned about $1,300 into more than seven figures across two small-account challenges. The description says about $1,000 to $500,000 in 2020 and a remaining $280 to $500,000 in 2025. YC says the 2025 start was accidental: he deposited about $2,000 to test a broker, lost part of it, and kept trading the roughly $280 that remained. He says the result is uncommon, and he puts skill near 80% and luck near 10% to 20%.',
      'He started with about $15,000 of savings, adding about $2,000 at a time for roughly half a year. He trades small caps because the percentage moves are larger and he does not want overnight holds. His mix is about 70% to 80% long and 20% to 30% short. The scanner looks for gappers with high volume, low float, and fresh news, and he also scans volatility halts. He often trades premarket because those hours have no volatility halt.',
      'The long example is GLTO. The host places it in premarket around 7:40, with about 19 million shares already traded. YC marks short-stop levels near 6.45 and 6.50, buys the hold of $6, adds, and sells around 6.67 to 6.70. The PAVS clip is described as a summer trade. He buys dips after upside halts, sells into later halt levels, then switches to short after a downside halt. He names offering risk after a halt and a long news halt on some NYSE stocks.',
      'He says he joined the U.S. Investing Championship in June 2025 with the challenge account, led for about three months, and was removed after a September return he describes as about 700%. He says the organizer questioned the broker and later suggested he might be a market maker. His site says the September figure was +1,701% and the December figure was +1,905%. The official boards checked here list him first through August and do not list him on the year-end board.',
    ],
    strategyDefinition:
      'A small-cap momentum process, mostly long. Scan premarket gappers for high volume, low float, and a fresh catalyst, and also watch volatility halts. On a long squeeze idea, mark the prices where short sellers are likely to have stops, and enter just before those levels so covering can push the move. Add while the squeeze continues, and sell into strength or into a halt level. After upside halts, buy the first dip if the resumption holds, and stop treating the long as valid when a hidden seller or a downside halt shows the move has turned. Short only the first setups after that turn, and stand aside when top gappers are small. The podcast shows recorded executions and does not provide a full trade blotter for either challenge.',
    strategySteps: [
      {
        title: 'Scan the premarket gappers',
        body: 'He looks for high volume, low float, and news or a theme that is active that day. He also scans for volatility halts. In a strong month he wants top gappers well above 30%, and he calls a day cool when the leaders are only up about 30%. Above about 80% is the kind of gap he treats as a good month.',
        rows: [
          { label: 'Scan', value: 'Gappers, volume, float, news, halts' },
          { label: 'Cool day', value: 'Top gappers around 30%' },
          { label: 'Hot month', value: 'Gappers above about 80%' },
        ],
      },
      {
        title: 'Prefer the long side, and trade premarket',
        body: 'He says volume is usually higher on the way up, so most of his trades are long. He takes only the first short setups after a reversal, then leaves when volume fades. Premarket matters because a news move can run without a volatility halt.',
        rows: [
          { label: 'Long share', value: 'About 70% to 80%' },
          { label: 'Short share', value: 'About 20% to 30%' },
          { label: 'Premarket reason', value: 'No volatility halt' },
        ],
      },
      {
        title: 'Enter just before clustered short stops',
        body: 'He tries to locate the prices where many short sellers placed stops. A push through those prices can force covering and speed up the squeeze. On GLTO he marks 6.45 and 6.50 as those levels, and he treats a hold of $6 as a sign that shorts are getting nervous.',
        rows: [
          { label: 'GLTO stop levels', value: 'About 6.45 and 6.50' },
          { label: 'Support tell', value: 'Hold of $6' },
          { label: 'First buy', value: 'About 2,000 shares' },
        ],
      },
      {
        title: 'Trade the halt resumption, then respect the turn',
        body: 'On PAVS he waits for an upside halt to resume and buys the dip, adding while the squeeze continues toward the next halt band. He sells into the halt rather than holding through it. After a downside halt he looks for a short. He says a long held into a halt can be hit by an offering, and that some NYSE news halts can last much longer and reopen sharply lower.',
        rows: [
          { label: 'PAVS dip area', value: 'About 15 to 15.6' },
          { label: 'Later halt band', value: 'About 19.6 to 20, then about 26' },
          { label: 'Bias change', value: 'Short after the first downside halt' },
        ],
      },
      {
        title: 'Cut size and time when the tape cools',
        body: 'He watches gap percentage to see whether small-cap momentum is still active. In a hot market he may trade from about 7:00 a.m. to 10:30 a.m. In a slow market he may trade only the first hour, and he sometimes takes August or December off. Locate fees, commissions, and execution speed matter because he enters and exits often, and he only borrows shares when the locate can be reused.',
        rows: [
          { label: 'Hot session', value: 'About 7:00 to 10:30' },
          { label: 'Slow session', value: 'About one hour from the open' },
          { label: 'Locate rule', value: 'Reusable locates only' },
        ],
      },
    ],
    tradeExample: [
      {
        stage: 'Setup',
        action: 'Mark the GLTO short-stop levels in premarket',
        example:
          'The host says the clip is premarket around 7:40, with about 19 million shares traded. YC marks 6.45 and 6.50 as levels that can trap short sellers, and he notes that the shares were cheap to borrow. The 24:48 frame shows a platform clock of 09/23/25 07:39 and a ladder around the mid-$6 area.',
      },
      {
        stage: 'Entry',
        action: 'Buy the hold of $6 and add on the push',
        example:
          'He first tests the break, exits when the candle fails to close near the high, then buys about 2,000 shares when $6 holds. He adds another 2,000 after the pop toward 6.20, and later adds again near 6.40 after a pullback from 6.50.',
      },
      {
        stage: 'Hold',
        action: 'Stay with the squeeze through the marked levels',
        example:
          'He says the break of 6.45 and 6.50 came faster than expected, and that he had about 4,000 shares when the first level broke. He adds into the high-of-day push rather than waiting for a later candle.',
      },
      {
        stage: 'Exit',
        action: 'Sell into the squeeze',
        example:
          'He says he sold around 6.67 to 6.70, into strength, because volume is highest during the squeeze. The clip commentary does not show a brokerage fill ticket for those prices.',
      },
      {
        stage: 'Loss',
        action: 'Treat a failed hold or a turn as the exit cue',
        example:
          'On the GLTO test entry he gets out when the candle does not close near the high. On PAVS he says the long thesis ends when a hidden seller holds the offer and the stock later takes a downside halt. He also says he lost money on early PAVS shorts and on dip buys taken while the trend was already turning.',
      },
    ],
    factChecks: [
      {
        claim: 'YC grew about $280 to about $500,000 in 2025',
        check:
          'The description, YC, and his site use this challenge. The site gives the finish as $503,247 after more than five months, with no added capital, and says Kinfo verified the run. The public Kinfo portfolio is marked Verified. Summing the daily profit series from May 28, 2025, the cumulative profit peaks at about $499,173 on November 17, 2025. That is close to a finish near $500,000 and below the site’s $503,247. The profit series alone does not print the starting cash or the ending equity.',
        status: 'partial',
      },
      {
        claim: 'The 2020 challenge grew about $1,000 to about $500,000',
        check:
          'The host says about $1,000 to half a million. His site says $1,024 on June 8, 2020, to $503,788 on June 18, 2021, and says only the first part of that challenge is on Kinfo because the later broker was not supported. The Kinfo profit series from June 8, 2020, through June 18, 2021, sums to about $206,623, and the last nonzero day in that window is April 30, 2021. The full $503,788 finish is not on that Kinfo series.',
        status: 'partial',
      },
      {
        claim: 'The two challenges turned about $1,300 into more than seven figures',
        check:
          'That line is the host’s introduction. The same episode later describes two finishes near half a million each, from starts near $1,000 and $280. Two finishes near $500,000 are not a seven-figure result from a $1,300 start.',
        status: 'conflict',
      },
      {
        claim: 'Y. Chiu led the 2025 U.S. Investing Championship stock division',
        check:
          'The official June 30, 2025 board lists Y. Chiu first at +299.7%. The July 31 board lists him first at +779.9%. The August 31 board lists him first at +635.1%. The July 30, 2025 Business Wire release, republished by Benzinga, also names Y. Chiu of chill-trading.com as the six-month leader at +299.7% among stock accounts under $1,000,000. The year-end board lists Martin Luk first at +969.8% and does not list Y. Chiu.',
        status: 'partial',
      },
      {
        claim: 'In September he reached about 700%, and the organizer removed him',
        check:
          'In the interview he says September reached about 700%. His site says September was +1,701% and December was +1,905%. Those two figures conflict. The official boards after August do not publish a September or December return for him. His account of the removal, the broker question, and the market-maker comment is his description of that dispute. The organizer’s side is not independently confirmed in this check.',
        status: 'conflict',
      },
      {
        claim: 'The GLTO clip is a premarket long around 6.45 to 6.70',
        check:
          'The host names GLTO, and the frames around 24:30 to 25:00 show a clock of September 23, 2025, near 7:39, with the ladder around $6.20 to $6.50. RTTNews at 7:45 a.m. ET that day reported GLTO up 93% at $5.80. The regular-session high on September 23, 2025, was $5.02, with a close of $4.22 and volume of about 54.2 million shares. The clip prices near $6.50 and the spoken sale near $6.70 sit above those public GLTO prints.',
        status: 'conflict',
      },
      {
        claim: 'The PAVS clip is a summer halt trade from about $9 to the mid-$20s',
        check:
          'The 31:00 frame shows the symbol PAVS, a last price near 16.29, and volume above 161 million shares. Halt records show a multi-halt PAVS session on June 9, 2026, with a day range high of $26.69. Yahoo’s later split-adjusted high of 2,669 matches $26.69 after the June 29, 2026 one-for-100 reverse split. The session and the high near $26 match the clip. The individual dip buys, adds, and short fills remain the commentary on the recording.',
        status: 'partial',
      },
      {
        claim: 'The episode is the full December 19, 2026 podcast',
        check:
          'The watch page video id matches aBRTH2gVYeY. Player length is 3,126 seconds, which is 52:06. The publish timestamp is December 19, 2026, Pacific time. The channel is Humbled Trader, shown with 1.5M subscribers. The player readout showed 52:05.',
        status: 'confirmed',
      },
    ],
    marketTable: [
      {
        item: 'Episode identity',
        video: 'Full podcast on Humbled Trader',
        record: 'Watch page id aBRTH2gVYeY, length 3,126 seconds, published Dec 19, 2026 Pacific time',
      },
      {
        item: '2025 challenge',
        video: '$280 to about $500,000',
        record: 'Site finish $503,247; Kinfo profit peak about $499,173 on Nov 17, 2025',
      },
      {
        item: '2020 challenge',
        video: 'About $1,000 to about $500,000',
        record: 'Site $1,024 to $503,788; Kinfo profit sum about $206,623 through Jun 18, 2021',
      },
      {
        item: 'June 2025 contest',
        video: 'Joined in June and moved to first place',
        record: 'Official board: Y. Chiu +299.7%, first in the $20,000+ stock division',
      },
      {
        item: 'July and August 2025',
        video: 'First place for about three months',
        record: 'July +779.9% and August +635.1%, both first on the official boards',
      },
      {
        item: 'September return',
        video: 'About 700% in the interview',
        record: 'His site says +1,701%; official boards after August do not list him',
      },
      {
        item: 'Year-end 2025',
        video: 'His site claims a final +1,905%',
        record: 'Official final stock-division leader: Martin Luk +969.8%',
      },
      {
        item: 'GLTO clip',
        video: 'Premarket long, stops near 6.45 and 6.50, sale near 6.67 to 6.70',
        record: 'Sep 23, 2025: RTTNews $5.80 at 7:45 a.m. ET; session high $5.02',
      },
      {
        item: 'PAVS clip',
        video: 'Summer halt trade, dip near 15, later halt near 26',
        record: 'Jun 9, 2026 halt session; adjusted day high $26.69',
      },
    ],
    risks: [
      'Small-cap momentum names can halt, gap, and reverse within minutes. A long held into a halt can reopen much lower, including after an offering.',
      'Premarket trading has wider spreads and thinner books. The GLTO clip is a premarket example, and the public prints for that morning do not match the clip prices.',
      'Adding size during a squeeze increases the loss if the move fails at the stop level. The GLTO adds go from 2,000 shares to a larger position before the sale.',
      'Short selling small caps adds borrow cost, locate availability, and squeeze risk. He says he lost money on early PAVS shorts before the downside turn.',
      'A challenge that starts near $280 uses high turnover and leverage. The same percentage path is not a typical small-account result, and he says beginners should not treat it as common.',
      'Kinfo can show a broker-linked profit series and still leave starting cash, withdrawals, and fees outside the figure a viewer first sees. The 2020 challenge is only partly on the public Kinfo series.',
      'Contest standings can change when an organizer stops publishing a participant. A mid-year lead is not a year-end title.',
      'The episode includes a broker sponsor segment and affiliate links. Those offers are separate from the trading record.',
      'The description says the episode is education, and that trading can produce losses.',
    ],
    gaps: [
      {
        gap: 'A reconciled ending balance of $503,247',
        why: 'The site prints that finish. The Kinfo profit series peaks near $499,173 and does not itself print the starting cash or the ending equity.',
      },
      {
        gap: 'The unsupported part of the 2020 challenge',
        why: 'His site says the later 2020 broker was not on Kinfo. The public profit series does not reach the $503,788 finish.',
      },
      {
        gap: 'The organizer’s written reason for the removal',
        why: 'YC describes the broker objection and the market-maker comment. This check confirmed the standings change and did not recover the organizer’s notice.',
      },
      {
        gap: 'A GLTO fill that matches the public tape',
        why: 'The clip is stamped September 23, 2025, and shows prices near $6.50. Public GLTO prints that morning are lower.',
      },
      {
        gap: 'PAVS fill tickets',
        why: 'The June 9, 2026 session and the high near $26.69 match the halt record. The individual buys and sells are commentary on the recording.',
      },
    ],
    notes: [
      'Views, likes, comments, and the 1.5M subscriber count were read from the YouTube page on Dec 26, 2026. The page showed 223,122 views, 2,215 likes, and 201 comments. The player title and video id matched the watch URL. Length is 3,126 seconds.',
      'The analysis uses the full episode. Frames were checked at 24:22, 24:48, 25:00, and 31:00. The GLTO frames show the September 23, 2025 clock. The PAVS frame shows the symbol and a price near 16.29.',
      'Independent checks use the official June, July, and August 2025 standings, the 2025 final standings, the Benzinga republication of the July 30, 2025 Business Wire release, the public Kinfo portfolio profit series, RTTNews of September 23, 2025, Yahoo daily bars, and the June 9, 2026 PAVS halt record.',
      'This workbook page reviews a public video for study.',
    ],
  },
  {
    id: 'k1N0CfONv5o',
    title: 'This 9EMA Strategy is Boring, But It Makes Me $27,997/Month',
    url: 'https://www.youtube.com/watch?v=k1N0CfONv5o',
    channel: 'Emmanuel Malyarovich',
    published: 'Sep 26, 2026',
    duration: '28:38',
    views: '154,740',
    likes: '2,932',
    comments: '148',
    status: 'ready',
    summary:
      'Emmanuel Malyarovich teaches a day-trading process built around the 9 EMA, with the 20 SMA and 200 SMA as context. He opens on a Charles Schwab performance page and says the strategy is the one behind a monthly income figure in the title. The chart examples are MRNA, Shopify, XENE, and GRML. The page shows a gain of $855,763.91 from May 14, 2024, to September 25, 2026.',
    verdict:
      'The lesson is a practical moving-average and price-action routine, and several example prices match the public daily bars. The Schwab page is shown on screen and is not an independent audit. The title’s $27,997 a month is not derived in the lesson, and it does not equal the on-screen gain divided by the on-screen window. The Shopify gap from 173 to 157 was not found in the daily record checked here.',
    stats: [
      { label: 'On-screen gain', value: '$855,763.91' },
      { label: 'On-screen window', value: 'May 14, 2024–Sep 25, 2026' },
      { label: 'On-screen cumulative return', value: '1,035.38%' },
      { label: 'Title monthly figure', value: '$27,997' },
      { label: 'Gain per month in that window', value: 'About $30,147' },
      { label: 'Spoken short bias', value: 'About 60% to 70%' },
    ],
    chapters: [
      {
        time: '0:00',
        title: 'Account claim and the 9 EMA lesson',
        detail: 'Schwab page, live capital, and the strategy outline',
      },
      {
        time: 'Stock selection',
        title: 'Gap scan and trending names',
        detail: 'TradingView premarket change, volume, and momentum',
      },
      {
        time: 'Power trend',
        title: 'MRNA and Shopify examples',
        detail: 'Pullbacks to the 9 EMA and the area between the 9 and the 20',
      },
      {
        time: 'Setups',
        title: 'Retracements and breakouts',
        detail: '40% to 60% pullback, tight base, stop beyond the swing',
      },
      {
        time: 'Sep 18, 2026',
        title: 'XENE short',
        detail: 'Gap-down breakdown, trailed stop, and a later giveback',
      },
      {
        time: 'GRML',
        title: 'Passed setup that later ran',
        detail: 'Deep retracement into the 200 SMA, then a move toward $18',
      },
    ],
    overview: [
      'The video has no chapter list. He opens by saying he has made a little over $850,000 day trading over a couple of years, more than a 1,000% return, on a personal Charles Schwab account in thinkorswim. He says he does not use prop-firm money, and that net contributions for the period were essentially nothing. The 0:12 and 0:22 frames show the Schwab performance page for May 14, 2024, through September 25, 2026.',
      'That page says the account gained $855,763.91, excluding net contributions. The cumulative return is 1,035.38%, and the annualized return is 178.97%. Beginning value is $199,529.29. Contributions are $21.91, withdrawals are $741,154.70, and ending value is $314,159.41. Investment gain and loss is $855,053.61, with $710.30 of income. The title’s $27,997 a month is not explained on that page or in the spoken lesson.',
      'The method uses the 9 EMA on the 1, 2, 5, 15, and 30-minute charts and on the hourly chart, plus the 20 SMA and the 200 SMA. He scans premarket gaps on TradingView and only wants stocks that are trending on high relative volume. He says he looks to short about 60% to 70% of the time. A flat, choppy 9 EMA is a reason to stand aside.',
      'The examples are an MRNA gap he says he did not trade, a Shopify gap-down trend, a September 18, 2026 XENE short that made about $1,200 before he gave some back, and a GRML setup from earlier that week that he passed because the pullback was too deep and sat at the 200 SMA. The description promotes a December 1 live class, a mentorship application, and a free course. The description’s disclaimer says he is not a financial adviser.',
    ],
    strategyDefinition:
      'An intraday trend process for gapping stocks with high relative volume. Put the 9 EMA, 20 SMA, and 200 SMA on the chart, and ignore the 9 EMA when it is flat and price is choppy. In a power trend, look for a pullback into the 9 EMA or into the area between the 9 EMA and the 20 SMA. For a retracement, prefer several bars in the pullback direction, a 40% to 60% retracement, and an entry bar such as a narrow-range bar, a doji, or a rejection tail. Enter beyond that bar and place the stop beyond the retracement low or high. For a breakout, wait for a tight base and enter beyond the base, with the stop on the other side. Trail a short by lowering the stop to each five-minute high. The video teaches this routine on chart examples and does not show a fill blotter for the claimed monthly income.',
    strategySteps: [
      {
        title: 'Scan for gaps and keep only trending names',
        body: 'Before the open he sorts TradingView’s extended-hours gainers and losers. He wants a catalyst, volume, and a stock that can move 10% to 30% after the open. The 9 EMA is reserved for stocks that are already trending. Sideways tape is a skip.',
        rows: [
          { label: 'Scanner', value: 'TradingView premarket change' },
          { label: 'Keep', value: 'Trending, high relative volume' },
          { label: 'Skip', value: 'Flat 9 EMA and choppy price' },
        ],
      },
      {
        title: 'Read the 9 EMA with the 20 and the 200',
        body: 'He uses the 9 EMA because it follows recent price more closely than a simple average. The 20 SMA is the medium average, and the area between the 9 and the 20 is his buy or sell zone on a pullback. The 200 SMA is treated as longer-term support or resistance. A 9 EMA that flattens or breaks is a sign the trend is slowing.',
        rows: [
          { label: 'Fast line', value: '9 EMA' },
          { label: 'Middle line', value: '20 SMA' },
          { label: 'Slow line', value: '200 SMA' },
        ],
      },
      {
        title: 'Use the smaller charts early, then step up',
        body: 'From 9:30 a.m. to about 10:00 a.m. he focuses on the 1-minute and 2-minute charts. After 10:00 a.m. he adds the 5-minute chart. He looks for the same pullback to line up across those timeframes, such as a 2-minute test of the 9 EMA while the 1-minute chart is basing at the 20 SMA.',
        rows: [
          { label: 'Open', value: '1-minute and 2-minute' },
          { label: 'After 10:00', value: 'Add the 5-minute' },
          { label: 'Also used', value: '15-minute, 30-minute, hourly' },
        ],
      },
      {
        title: 'Take a retracement only in the 40% to 60% zone',
        body: 'After a rally he wants a clean pullback, often three or more bars in the same direction, into the 9 EMA or the 20 SMA. The pullback should retrace about 40% to 60% of the prior move. A deeper pullback shows weakness. A shallow pullback can fail on the first breakout. The entry is beyond the entry bar, and the stop is beyond the retracement extreme.',
        rows: [
          { label: 'Retracement', value: 'About 40% to 60%' },
          { label: 'Entry bar', value: 'Narrow range, doji, or rejection tail' },
          { label: 'Stop', value: 'Beyond the retracement low or high' },
        ],
      },
      {
        title: 'Break out of a tight base and trail the winner',
        body: 'A breakout needs a tight consolidation. He avoids sloppy bases, long tails, and failed pushes. The entry is beyond the base, and the stop is on the other side of the base. On the XENE short he says he lowered the stop to each five-minute high and exited when price took out the high of a bottoming tail.',
        rows: [
          { label: 'Base', value: 'Tight consolidation' },
          { label: 'Entry', value: 'Beyond the base high or low' },
          { label: 'Trail', value: 'Five-minute swing highs on the short' },
        ],
      },
    ],
    tradeExample: [
      {
        stage: 'Setup',
        action: 'Use the September 18, 2026 XENE gap down',
        example:
          'He says XENE, which the captions render as Xen, closed near $57 and opened near $44, a gap of about 23%. Yahoo shows the September 17, 2026 close at $57.35 and the September 18 open at $44.02, a gap of about 23.2%. He says the stock was already trending down.',
      },
      {
        stage: 'Entry',
        action: 'Short the one-minute breakdown about 15 minutes after the open',
        example:
          'He says price dropped, then based near the 9 EMA without a perfect touch. His entry was below that base, and the stop was above the base. The video shows the chart markup. It does not show the broker fill.',
      },
      {
        stage: 'Hold',
        action: 'Trail the stop down the five-minute highs',
        example:
          'He says he lowered the stop to the high of each successive five-minute bar as the decline continued. The original stop stayed above the entry base until the trail began.',
      },
      {
        stage: 'Exit',
        action: 'Cover when the bottoming tail is taken out',
        example:
          'He says he exited when price traded above the high of a bottoming tail, which he read as buyers taking control. He says the morning trade made about $1,200, and that he later gave some of the day’s profit back.',
      },
      {
        stage: 'Loss',
        action: 'Pass when the pullback is too deep',
        example:
          'On GRML he says the stock gapped from about $2.83, opened the next day near $7.30, and later traded near $18. He passed a five-minute retracement because price had given back more than the prior rally and was sitting at the 200 SMA. Yahoo shows the September 18, 2026 close at $2.85, the September 21 open at $7.33 and high at $11.68, and the September 22 high at $18.21.',
      },
    ],
    factChecks: [
      {
        claim: 'He made a little over $850,000, more than a 1,000% return, on a personal Schwab account',
        check:
          'The 0:12 and 0:22 frames show a Schwab performance page from May 14, 2024, to September 25, 2026. The page says the account gained $855,763.91 excluding net contributions, with a cumulative return of 1,035.38%. That matches “a little over $850,000” and “over a 1,000% return.” The page is a screen share of his login. It is not an independent audit, and it covers the whole account rather than the 9 EMA alone.',
        status: 'partial',
      },
      {
        claim: 'Net contributions for the period were essentially nothing',
        check:
          'The same page shows contributions of $21.91 and withdrawals of $741,154.70. New deposits are close to nothing. Beginning value was already $199,529.29, so the window does not start from a small account. Ending value is $314,159.41 after the withdrawals.',
        status: 'partial',
      },
      {
        claim: 'The strategy makes him $27,997 a month',
        check:
          'The title uses $27,997 a month. The spoken lesson does not calculate that figure. The on-screen gain of $855,763.91 over the 864 days from May 14, 2024, to September 25, 2026, is about $30,147 per month. The title number is not the average of the page he shows.',
        status: 'conflict',
      },
      {
        claim: 'MRNA gapped from about $63 to $115 and rallied to about $174',
        check:
          'Yahoo shows MRNA closing at $62.96 on August 18, 2026, opening at $116.02 on August 19, and printing a high of $176.66 and a close of $174.38 that day. Those prices match his example closely. He says he did not catch that trade.',
        status: 'confirmed',
      },
      {
        claim: 'Shopify gapped from 173 to an open of 157, about a 9% gap down',
        check:
          'He presents this as the downside power-trend example and does not give the date. Daily Shopify bars checked from 2015 through December 2026 do not show a prior close near 173 and an open near 157. A 9% gap down from 173 would open near 157.4. That daily print was not found.',
        status: 'partial',
      },
      {
        claim: 'XENE gapped from about $57 to about $44 on September 18, 2026, and the short made about $1,200',
        check:
          'The September 17 close of $57.35 and the September 18 open of $44.02 match the gap. The September 18 low was $39.08. The $1,200 result and the later giveback are his figures. No fill ticket is shown.',
        status: 'partial',
      },
      {
        claim: 'GRML gapped from $2.83, opened near $7.30, and later reached about $18',
        check:
          'Yahoo shows a September 18, 2026 close of $2.85. September 21 opened at $7.33 and reached $11.68. September 22 opened at $13.70 and reached $18.21. Those prices match the path he describes. He says he did not take the setup.',
        status: 'confirmed',
      },
      {
        claim: 'The video is the September 26, 2026 lesson',
        check:
          'The watch page video id matches k1N0CfONv5o. Duration is 28:38. The publish timestamp is September 26, 2026, Pacific time. The channel is Emmanuel Malyarovich, shown with 185K subscribers. The description still advertises a December 1 live class.',
        status: 'confirmed',
      },
    ],
    marketTable: [
      {
        item: 'Episode identity',
        video: 'Full lesson on Emmanuel Malyarovich',
        record: 'Watch page id k1N0CfONv5o, duration 28:38, published Sep 26, 2026 Pacific time',
      },
      {
        item: 'Schwab gain',
        video: 'A little over $850,000 and over 1,000%',
        record: 'On-screen page: $855,763.91 and 1,035.38% from May 14, 2024 to Sep 25, 2026',
      },
      {
        item: 'Monthly title figure',
        video: '$27,997 a month',
        record: 'On-screen gain divided by that window is about $30,147 a month',
      },
      {
        item: 'Starting capital in the window',
        video: 'Contributions essentially nothing',
        record: 'Contributions $21.91; beginning value $199,529.29',
      },
      {
        item: 'MRNA example',
        video: 'Gap from about $63 to $115, rally to about $174',
        record: 'Aug 18, 2026 close $62.96; Aug 19 open $116.02, high $176.66, close $174.38',
      },
      {
        item: 'Shopify example',
        video: 'Prior close 173, open 157, about a 9% gap down',
        record: 'No daily bar in the checked history matches that prior close and open',
      },
      {
        item: 'XENE example',
        video: 'Sep 18, 2026 gap from about $57 to about $44',
        record: 'Sep 17 close $57.35; Sep 18 open $44.02, low $39.08',
      },
      {
        item: 'GRML example',
        video: 'Gap from $2.83, next open about $7.30, later about $18',
        record: 'Sep 18 close $2.85; Sep 21 open $7.33, high $11.68; Sep 22 high $18.21',
      },
    ],
    risks: [
      'The 9 EMA is a lagging average. A touch can fail, and he says a perfect touch is not required, which leaves the entry discretionary.',
      'Gap stocks can reverse through the pullback low or high quickly. The stop beyond the retracement is the planned loss, and a gap through that stop can be larger.',
      'Shorting about 60% to 70% of the time adds borrow, locate, and squeeze risk on the same high-volume names.',
      'A 40% to 60% retracement rule will miss moves that never pull back that far, and it will also sit out deep flushes that later recover, as in his GRML example.',
      'The Schwab page shows account gain for a window that began with about $199,529 already in the account. The return percentage is not the result of starting from a small deposit.',
      'The title’s monthly figure is not tied to a stated month on the page. A viewer can mistake the title for a current monthly paycheck.',
      'The video sells a mentorship and a paid path around a free class. The chart lesson and the offer are presented together.',
      'He shows winning and passed examples. The lesson does not include a losing-trade sample or a win rate.',
      'The description says the video is educational and that trading losses are the viewer’s responsibility.',
    ],
    gaps: [
      {
        gap: 'An independent audit of the Schwab page',
        why: 'The performance page is visible on his login. No third-party statement or trade export is attached.',
      },
      {
        gap: 'The calculation behind $27,997 a month',
        why: 'The title uses that figure. The lesson and the on-screen window do not produce it.',
      },
      {
        gap: 'The Shopify example date',
        why: 'The spoken 173 to 157 gap was not found on the daily record, and the video does not give the session date in the captions reviewed here.',
      },
      {
        gap: 'XENE fill prices',
        why: 'The gap matches the daily bar. The entry, trail, $1,200 result, and later giveback are spoken.',
      },
      {
        gap: 'A losing 9 EMA trade',
        why: 'The examples are a missed MRNA trend, a Shopify illustration, a winning XENE short, and a passed GRML setup.',
      },
    ],
    notes: [
      'Views, likes, comments, and the 185K subscriber count were read from the YouTube page on Dec 26, 2026. The page showed 154,740 views, 2,932 likes, and 148 comments. The player title and video id matched the watch URL. Duration is 28:38.',
      'The analysis uses the full video. Frames were checked at 0:12 and 0:22. Both frames show the Schwab performance page. The video has no chapter markers, so the chapter list on this page groups the lesson by topic.',
      'Independent checks use the on-screen Schwab figures and Yahoo daily bars for MRNA, SHOP, XENE, and GRML.',
      'This workbook page reviews a public video for study.',
    ],
  },
  {
    id: 'PL7LKUsCgIQ',
    title:
      'Trading WORLD CHAMPION Reveals the Orderflow Strategy That Won the Robbins Cup (Step-by-Step)',
    url: 'https://www.youtube.com/watch?v=PL7LKUsCgIQ',
    channel: 'IQCapital',
    published: 'Aug 11, 2026',
    duration: '58:00',
    views: '3,050,725',
    likes: '49,278',
    comments: '2,621',
    status: 'ready',
    summary:
      'IQCapital interviews Chris Creamer on the full studio episode. He draws an order-flow process: gamma regime, value-area location, Fibonacci discount, and an absorption entry on MNQ. The host’s first question names the July monthly micro championship. The title and description call him a Robbins World Cup champion. The official standings list Christopher Creamer first in the July 2026 Monthly Micro Day Trading Championship at 100.2%.',
    verdict:
      'The July monthly micro win is on the official World Cup Trading Championships standings. That contest ran from July 1 to July 31, 2026. The title’s World Cup and Robbins Cup wording is broader than that monthly result. The whiteboard lesson is detailed, and the episode does not show the competition trades.',
    stats: [
      { label: 'Official July result', value: '1st, 100.2%' },
      { label: 'Contest window', value: 'Jul 1–31, 2026' },
      { label: 'Spoken win rate', value: 'About 60% to 65%' },
      { label: 'Spoken profit factor', value: 'About 1.8' },
      { label: 'Spoken typical result', value: 'About 1.5R to 2R' },
      { label: 'Volume skip', value: 'MNQ 5-minute below 20,000' },
    ],
    chapters: [
      {
        time: '0:00',
        title: 'World Champion at 26: Why Entries Are the FINAL 10%',
        detail: 'Contest billing, forced participation, and the first 90 minutes',
      },
      {
        time: '7:38',
        title: 'Before the Open: GAMMA Regime and Where to Do Business',
        detail: 'Value structure, naive GEX, and discount versus premium',
      },
      {
        time: '17:11',
        title: 'The ENTRY: Absorption, Stop, Target and a 65% Win Rate',
        detail: 'Footprint confirmation, stop, target, and risk rules',
      },
      {
        time: '39:09',
        title: 'From Debt to CHAMPION: How He Eliminated the Bad Losses',
        detail: 'A-game and C-game sessions, two-loss stop, and 90-minute cutoff',
      },
    ],
    overview: [
      'The cold open calls Creamer one of the youngest World Cup day-trading champions and says he made 100% in a single month. The host then asks about the Micro Day Trading Championship for July and a 100% return at age 26. Creamer says the entry is only the last 5% to 10%, after context and location. He trades the first hour and a half of the New York open, and sometimes the Asia session. He mainly trades MNQ order flow.',
      'Before the open he wants the higher-timeframe value structure: value up, value down, or sideways. He uses naive gamma exposure from Tanuki Trade, including the call wall, put wall, and gamma flip, as a volatility regime rather than a directional signal. Positive gamma is described as a dampening regime. Negative gamma is described as an amplifier. He says this preparation is finished before the open.',
      'Location is a pullback into discount in a value-up structure, or into premium in a value-down structure. Discount is below the value area. He draws Fibonacci levels at 0.705, 0.788, and 0.886 from the swing, and he wants that zone outside the value area. A trade through 0.886 invalidates the idea. Confirmation is absorption: aggressive selling at the extreme that fails to push price, then a shift back to buyers, with the stop beyond the failed sellers.',
      'He usually targets swing points and says the result is often about 1.5R to 2R, with a win rate around 60% to 65% and a profit factor around 1.8. He skips the setup when MNQ five-minute volume falls below 20,000 contracts, stops after two losses, and stops about 90 minutes after the open. He says evaluation trading is aggressive. The episode includes an IQCapital funding offer. His later video on the same win says contest trading used adding to winners and differed from normal funded trading.',
    ],
    strategyDefinition:
      'An MNQ day-trading process that starts before the open. Mark whether value is migrating up, down, or sideways, and read naive gamma exposure as the volatility regime. Wait for price to leave the value area into discount or premium, preferably inside a Fibonacci zone from 0.705 to 0.886 that sits outside value. On the five-minute footprint, require absorption at the extreme and a shift of dominance back in the direction of the higher-timeframe structure. Place the stop beyond the failed aggressive side, and target a swing point, often for about 1.5R to 2R. Skip the trade when five-minute MNQ volume is below 20,000 contracts, stop after two losses, and stop about 90 minutes after the New York open. The episode draws this process and does not replay the July contest fills.',
    strategySteps: [
      {
        title: 'Read the environment before the open',
        body: 'He starts with higher-timeframe structure on the hourly chart and sometimes the four-hour chart. The question is whether value is being built higher, lower, or sideways. Naive GEX tells him whether the day is more likely to dampen or amplify moves. He also notes the call wall, put wall, and gamma flip. Positive or negative gamma is a volatility read, not an automatic long or short.',
        rows: [
          { label: 'Structure', value: 'Value up, value down, or sideways' },
          { label: 'Gamma tool', value: 'Tanuki Trade, naive GEX' },
          { label: 'When', value: 'Before the New York open' },
        ],
      },
      {
        title: 'Wait for location outside value',
        body: 'In a value-up structure he wants a pullback into discount, below the value area, rather than a chase in premium. In a value-down structure the short location is premium. He wants a swing point and, if possible, a sweep before the pullback. A fast, low-volume move through an area is treated as inefficient and more likely to be revisited.',
        rows: [
          { label: 'Long location', value: 'Discount, below value-area low' },
          { label: 'Short location', value: 'Premium, above value-area high' },
          { label: 'Avoid', value: 'Chasing the expensive side of value' },
        ],
      },
      {
        title: 'Draw the Fibonacci zone and require it outside value',
        body: 'He measures from swing low to swing high, or the reverse for a short, and marks 0.705, 0.788, and 0.886. The zone needs to sit outside the value area. If price trades through 0.886 without shifting dominance back, he does not take the trade.',
        rows: [
          { label: 'Fib levels', value: '0.705, 0.788, 0.886' },
          { label: 'Must sit', value: 'Outside the value area' },
          { label: 'Invalidation', value: 'Trade through 0.886' },
        ],
      },
      {
        title: 'Enter only after absorption and a shift of dominance',
        body: 'On the five-minute footprint he wants aggressive participation at the extreme and no result from that effort. For a long, that is heavy selling in discount that fails, then a bullish shift with buyers lifting the offer. He waits for a second failed push before entering. Absorption alone is not the entry. He uses an imbalance highlight at 400% or more as one cue on his chart.',
        rows: [
          { label: 'Chart', value: 'MNQ 5-minute footprint' },
          { label: 'First clue', value: 'Aggressive flow at the extreme, no result' },
          { label: 'Trigger', value: 'Second failure and a shift of dominance' },
        ],
      },
      {
        title: 'Place the stop, target a swing, and obey the session rules',
        body: 'The stop goes beyond the failed sellers or buyers. The first management check is whether price can reclaim the value area. Failure to reclaim can mean breakeven or an exit. The usual target is a swing high or low. He says results often land around 1.5R to 2R. He stops after two losses, stops about 90 minutes after the open, and skips the setup when five-minute MNQ volume is below 20,000 contracts.',
        rows: [
          { label: 'Stop', value: 'Beyond the failed aggressive side' },
          { label: 'Target', value: 'Swing point, often 1.5R to 2R' },
          { label: 'Session stops', value: 'Two losses, or about 90 minutes' },
        ],
      },
    ],
    tradeExample: [
      {
        stage: 'Setup',
        action: 'Mark a value-up day and a negative gamma regime',
        example:
          'The whiteboard example assumes value has been building higher and the day opens in negative gamma, so moves may be faster. The 8:40 frame shows the environment drawing: a rising structure with higher value areas. No contest date or contract price is written on that board.',
      },
      {
        stage: 'Entry',
        action: 'Buy only after sellers fail in discount',
        example:
          'Price drops out of the value area into discount after the New York open. He wants selling concentrated at the low, a bullish close, a pullback, and a second failure of sellers at a higher low. The long is taken when dominance shifts back up. The episode draws this sequence and does not show a live fill.',
      },
      {
        stage: 'Hold',
        action: 'Require a reclaim of the value area',
        example:
          'After entry he wants buyers to reclaim the value area. If aggressive buying cannot get back inside value, he says he will move to breakeven or cut the trade. While the trade works, he trails behind continued buyer aggression on the footprint.',
      },
      {
        stage: 'Exit',
        action: 'Target a swing point and trail on the way',
        example:
          'He may take the point of control as a first reference and usually aims for a swing high where orders cluster. He says the managed result is often about 1.5R to 2R, and that a runner can be larger. The whiteboard example does not mark a specific exit price.',
      },
      {
        stage: 'Loss',
        action: 'Stand aside when confirmation or volume is missing',
        example:
          'A trade through 0.886 invalidates the long. A five-minute MNQ bar under 20,000 contracts is a skip. A second loss ends the session. He also calls an entry taken only because price is in discount, without absorption, a bad trade even if it later wins.',
      },
    ],
    factChecks: [
      {
        claim: 'Chris Creamer won the July 2026 monthly micro day-trading championship with about a 100% return',
        check:
          'The official World Cup Trading Championships standings list the 2026 July Monthly Micro Day Trading Championship as final, with Christopher Creamer first at 100.2% for July 1 through July 31, 2026. The host’s first question names that monthly micro contest and the 100% month. The 100.2% result matches the spoken 100% month.',
        status: 'confirmed',
      },
      {
        claim: 'He is a Robbins World Cup champion, and this is the strategy that won the title',
        check:
          'The title, the description, and the cold open use World Cup champion and Robbins Cup language. The official result is the July monthly micro contest, not the annual World Cup Championship. Creamer says the whiteboard process is the strategy he used, with edge cases. His August 30, 2026 video says contest trading was more aggressive than funded trading and included adding to winners. The title is broader than the official monthly result.',
        status: 'overstated',
      },
      {
        claim: 'He is 26 years old',
        check:
          'The host and the narration say he is 26. No identity document is shown. The age is part of the interview billing.',
        status: 'self-reported',
      },
      {
        claim: 'The process wins about 60% to 65% of the time, with a profit factor around 1.8',
        check:
          'He gives those figures and says they fluctuate. The episode shows no trade export, sample size, or contest blotter behind the win rate or the profit factor.',
        status: 'self-reported',
      },
      {
        claim: 'Most trades finish around 1.5R to 2R',
        check:
          'He says that is the usual managed result, and that a runner can reach a larger multiple. No distribution of contest or funded trades is shown.',
        status: 'self-reported',
      },
      {
        claim: 'He skips the setup when MNQ five-minute volume falls below 20,000 contracts',
        check:
          'This is his participation rule, tied to the first 90 minutes and the fade into lunch. The episode does not show a volume study that sets 20,000 as the cutoff.',
        status: 'self-reported',
      },
      {
        claim: 'The episode is the full August 11, 2026 interview',
        check:
          'The watch page video id matches PL7LKUsCgIQ. Duration is 58:00. The publish timestamp is August 11, 2026, Pacific time. The channel is IQCapital, shown with 110K subscribers. The page showed 3,050,725 views, 49,278 likes, and 2,621 comments.',
        status: 'confirmed',
      },
    ],
    marketTable: [
      {
        item: 'Episode identity',
        video: 'Full interview on IQCapital',
        record: 'Watch page id PL7LKUsCgIQ, duration 58:00, published Aug 11, 2026 Pacific time',
      },
      {
        item: 'Contest result',
        video: '100% month and World Cup champion billing',
        record: 'Official standings: Christopher Creamer, 1st, 100.2%, July 1–31, 2026 monthly micro',
      },
      {
        item: 'Contest type',
        video: 'Title: Robbins Cup; host question: monthly micro championship',
        record: 'The official board names the July Monthly Micro Day Trading Championship',
      },
      {
        item: 'Contest versus funded trading',
        video: 'He says the whiteboard process is what he traded',
        record: 'His Aug 30, 2026 video says contest trading added to winners and differed from funded trading',
      },
      {
        item: 'Win rate and profit factor',
        video: 'About 60% to 65%, profit factor about 1.8',
        record: 'Spoken figures; no trade log on the episode',
      },
      {
        item: 'Whiteboard',
        video: 'Environment, location, and confirmation',
        record: '8:40 frame shows the environment drawing; no dated contest chart',
      },
    ],
    risks: [
      'MNQ is a leveraged futures contract. A stop beyond the failed side can still be hit, and a fast negative-gamma move can fill beyond the planned stop.',
      'The 1.5R evaluation example uses a small drawdown budget. Risking enough to matter on that budget can fail the account in a short losing streak.',
      'Naive gamma exposure is a simplified options-hedging read. He says he uses it for regime, and a wrong regime call can still leave the trader in a choppy open.',
      'Absorption is discretionary. He says absorption happens often and is not an automatic reversal. Entering early is the bad-loss case he describes.',
      'A monthly contest return of 100.2% is one month on one scored account. His own later video says that contest was traded differently from a funded account.',
      'Adding to winners, which he describes elsewhere for the contest, increases exposure after the trade is working and can give back open profit quickly.',
      'The two-loss stop and the 90-minute cutoff are personal rules. Ignoring them is the C-game pattern he says damages a week of good sessions.',
      'The episode includes an IQCapital evaluation offer. Evaluation fees and drawdown rules are separate from the contest result.',
      'The description says the episode is educational and that leveraged trading can lose the allocated capital.',
    ],
    gaps: [
      {
        gap: 'The July contest trade log',
        why: 'The official board confirms the 100.2% monthly result. The episode draws the process and does not show the contest entries and exits.',
      },
      {
        gap: 'An annual World Cup title',
        why: 'The title uses World Cup and Robbins Cup wording. The official result checked here is the July monthly micro championship.',
      },
      {
        gap: 'The win-rate sample',
        why: 'The 60% to 65% win rate and the 1.8 profit factor have no trade count or date range on the episode.',
      },
      {
        gap: 'A dated MNQ example with prices',
        why: 'The whiteboard uses a generic discount long. No session date, entry price, or stop price is marked.',
      },
      {
        gap: 'The gamma levels from a contest day',
        why: 'He names Tanuki Trade and naive GEX. The episode does not show the gamma map from a July 2026 session.',
      },
    ],
    notes: [
      'Views, likes, comments, and the 110K subscriber count were read from the YouTube page on Dec 26, 2026. The page showed 3,050,725 views, 49,278 likes, and 2,621 comments. The player title and video id matched the watch URL. Duration is 58:00.',
      'The analysis uses the full episode. A frame at 8:40 shows the environment whiteboard. Chapter titles follow the video’s chapter list.',
      'Independent checks use the official World Cup Trading Championships standings page for the July 2026 monthly micro contest, and Creamer’s August 30, 2026 video on the difference between contest trading and funded trading.',
      'This workbook page reviews a public video for study.',
    ],
  },
  {
    id: '4R6yZ1BGakM',
    title:
      '100% Pass: My Foolproof Method To GUARANTEE Passing Prop Challenges',
    url: 'https://www.youtube.com/watch?v=4R6yZ1BGakM',
    channel: 'Waqar Asim',
    published: 'Feb 8, 2026',
    duration: '28:37',
    views: '88,760',
    likes: '3,301',
    comments: '328',
    status: 'ready',
    summary:
      'Waqar Asim presents the Golden Bullet tracker as a way to pass a prop evaluation in one winning trade, even after a losing streak. The video walks through a spreadsheet, and the downloaded guide and tracker sit beside that lesson. The title calls the method foolproof and guaranteed. The on-screen logs include paths that print a drawdown beyond 10%, and the 50,000-dollar demo ends below the phase-one target.',
    verdict:
      'The risk arithmetic on the 100,000-dollar, 1-to-4 example matches the trade log. The guarantee does not. A typical 10% maximum-loss rule fails the account before several of the “still funded” recoveries, and FundedNext and FTMO both require more than one trading day. The downloaded workbook is a shorter, partly broken sheet, not the v2.0 dashboard used in the lesson.',
    stats: [
      { label: 'Title claim', value: '100% pass, guaranteed' },
      { label: 'Demo account', value: '$100,000 phase 1, 8%' },
      { label: '1:4 first risk', value: '2.00% / $2,000' },
      { label: '6.5R first risk on screen', value: '1.23% / $1,231' },
      { label: 'Worst printed drawdown', value: '11.33% on the $100k log' },
      { label: 'Downloaded tracker start', value: '$200,000, first trade a loss' },
    ],
    chapters: [
      {
        time: '0:00',
        title: 'Introduction to prop trading',
        detail: 'Interview claim, payout statistics, and the foolproof line',
      },
      {
        time: '0:28',
        title: 'Understanding the game',
        detail: 'Evaluation fees, simulated accounts, and aggressive risk',
      },
      {
        time: '2:26',
        title: 'Golden bullet strategy tracker',
        detail: 'Dashboard tour, 8% target, and one trade to pass',
      },
      {
        time: '10:01',
        title: 'Configuring the strategy',
        detail: 'Win rate, take-profit split, and the 1-to-4 example',
      },
      {
        time: '13:54',
        title: 'Simulating high risk trading',
        detail: 'One-win pass, then breakeven and three losses',
      },
      {
        time: '18:31',
        title: 'Scenario analysis and results',
        detail: '1-to-3 and 1-to-10 path, partials, and the 18% win-rate story',
      },
      {
        time: '21:04',
        title: 'Top prop firm recommendations',
        detail: 'FundedNext, Alpha Capital, FTMO, Funding Pips, and The5ers',
      },
      {
        time: '23:30',
        title: 'Realistic simulation analysis',
        detail: '$50,000 account, two trades to pass, and a long log',
      },
      {
        time: '26:13',
        title: 'Final tips and conclusion',
        detail: 'Web tracker card, community offer, and the restricted-trader line',
      },
    ],
    overview: [
      'He opens by saying three years of interviews, including more than 100 conversations, taught him how the largest prop-payout traders treat evaluations as a separate game. He says fewer than 1% of traders reach a payout and fewer than 0.4% reach a second payout. The title and the 2:01 line call the method a 100% foolproof system for guaranteed funding if a few minimum conditions are met.',
      'The lesson treats the evaluation fee as the real risk and the payout as the reward. He says million-dollar payout traders spent $100,000 to $400,000 on evaluations, which he calls a 1-to-4 to 1-to-10 return. The plan is to risk aggressively only in the evaluation, pass in one to three trades, discard failed accounts, and recycle payouts into more challenges. The description links the free tracker and affiliate discounts at FundedNext and Alpha Capital.',
      'On screen he uses a Google Sheet titled Prop Firm Challenge Risk Management System, v2.0, 2026 Edition. The master key takes starting balance, phase, profit target, trades to pass, take-profit levels, and win rate. The live dashboard shows balance, target, distance, drawdown room, and the next suggested risk. The first tour, at 2:30, is a $100,000 phase-one account with an 8% target, one trade to pass, a single 1-to-3 target, and a 50% win rate. Suggested risk there is 2.67%, or $2,667.',
      'For the main demo he switches to one target at 1-to-4. The dashboard then shows 2.00% risk and $2,000. A full win adds $8,000 and prints a $108,000 balance. The harder path is breakeven, then three losses. The log raises risk from 2.00% to 2.55%, 3.27%, and 4.23%. After the third loss the balance is $92,375 and the drawdown is 7.63%. The next win risks $3,906, adds $15,625, and prints $108,000.',
      'A later path uses his 1-to-3 and 1-to-10 split. The first full win on that setting risks 1.23%, or $1,231, and again prints $108,000. He then enters a long mixed sequence and says the account never crossed 10% down. The 19:55 frame shows that same log at $88,666 and 11.33% drawdown before a partial win and a later recovery. The $50,000 demo likewise prints 10.18% drawdown, and the last win on that log leaves $53,018 against a $54,000 target. Near the end he shows a different web tracker, with a 1-to-3 and 1-to-9 split and a 6.0R full win.',
    ],
    strategyDefinition:
      'An evaluation-only risk plan. Enter the account size, phase target, number of winning trades required, take-profit split, and win rate. Take the tracker’s suggested risk on the next trade. After a loss or a partial result, the next risk rises so that one full win can cover the open gap to the profit target. A full win is meant to finish the phase. Losses are treated as the cost of the challenge fee, and the trader is expected to buy another evaluation rather than nurse a deep drawdown. The video applies this only to the challenge. The guide says funded trading should be conservative. The lesson does not teach the entry itself.',
    strategySteps: [
      {
        title: 'Set the challenge rules in the master key',
        body: 'He starts with a $100,000 phase-one account and an 8% target, which puts the finish line at $108,000. Phase two in the same sheet is described as 5%. Trades to pass can be 1 for the aggressive version, or 2 or 3 if a firm limits how much one trade may contribute. The guide lists typical daily loss at 5% and maximum drawdown at 10%.',
        rows: [
          { label: 'Phase 1 target in the demo', value: '8%, or $8,000 on $100,000' },
          { label: 'Aggressive pass setting', value: '1 winning trade' },
          { label: 'Guide daily and max loss', value: 'Typically 5% and 10%' },
        ],
      },
      {
        title: 'Choose the take-profit split',
        body: 'His personal split is half the volume at 1-to-3 and half at 1-to-10, which makes a full win 6.5R and a partial win 1.5R. The simple demo uses no first target and one 1-to-4 target on the full volume. The guide also shows that 1-to-4 alternative. The web tracker shown at the end uses 1-to-3 and 1-to-9, for a 6.0R full win.',
        rows: [
          { label: 'Personal split', value: '50% at 1:3, 50% at 1:10, full win 6.5R' },
          { label: 'Simple demo', value: '100% at 1:4' },
          { label: 'End-card web tracker', value: '1:3 and 1:9, full win 6.0R' },
        ],
      },
      {
        title: 'Take the suggested risk and log the outcome',
        body: 'The dashboard converts the suggested percent into dollars. He logs the date, pair, session, and outcome. A win, partial win, loss, or breakeven updates the balance and the next risk. After the account reaches the target, the next suggested risk on the 1-to-4 log drops to zero.',
        rows: [
          { label: '1:4 start', value: '2.00% and $2,000' },
          { label: 'After three losses on that path', value: '4.23% and $3,906' },
          { label: '6.5R start on screen', value: '1.23% and $1,231' },
        ],
      },
      {
        title: 'Raise risk after losses so one win can finish',
        body: 'Each loss widens the gap to the target, so the next suggested risk increases. On the 1-to-4 path, a breakeven leaves risk at 2.00%. The following losses move the balance to $98,000, $95,500, and $92,375. One full win at 4.23% is sized to land on $108,000. The same idea is what he calls the golden bullet.',
        rows: [
          { label: 'Loss path', value: 'Breakeven, then three losses' },
          { label: 'Balance before the recovery win', value: '$92,375' },
          { label: 'Recovery win', value: '$15,625, balance $108,000' },
        ],
      },
      {
        title: 'Stay inside the firm rules, then repeat across accounts',
        body: 'He says the risk should stay under the daily loss limit and the maximum drawdown. If the account fails, the fee is treated as spent and another evaluation is bought. He wants several funded accounts, then a few percent of profit for a payout, and he names $1 million of funding across three or four firms as the sweet spot. The guide adds a lot-size calculator and spread and commission inputs. Those inputs are not part of the video demo.',
        rows: [
          { label: 'Spoken cutoff', value: 'Stay below daily loss and max drawdown' },
          { label: 'Failed account', value: 'Fee is the loss; buy another evaluation' },
          { label: 'Guide extras', value: 'Lot size, spread, and commission' },
        ],
      },
    ],
    tradeExample: [
      {
        stage: 'Setup',
        action: 'Load a $100,000 phase-one account and a 1-to-4 target',
        example:
          'The 14:20 dashboard shows a $100,000 balance, an $108,000 target, $8,000 still needed, and $10,000 of drawdown room. Suggested risk is 2.00%, or $2,000. A full win at 1-to-4 is $8,000.',
      },
      {
        stage: 'Entry',
        action: 'Log the first outcomes on the 1-to-4 sheet',
        example:
          'The 16:00 trade log starts with a breakeven at 2.00% and $2,000, balance unchanged at $100,000. The next loss at the same risk takes the balance to $98,000 and a 2.00% drawdown.',
      },
      {
        stage: 'Add',
        action: 'Let the suggested risk rise after each further loss',
        example:
          'The next loss uses 2.55% and $2,500, leaving $95,500 and a 4.50% drawdown. The third loss uses 3.27% and $3,125, leaving $92,375 and a 7.63% drawdown. The pending row then shows 4.23% and $3,906.',
      },
      {
        stage: 'Exit',
        action: 'Take one full win at the raised risk',
        example:
          'The 16:55 log marks that next trade as a win. Profit is $15,625, the balance prints $108,000, drawdown returns to 0.00%, and the distance to target is $0. He describes this as passing phase one in that single winning trade.',
      },
      {
        stage: 'Loss',
        action: 'Compare the longer 6.5R log with the spoken drawdown claim',
        example:
          'On the later mixed path, the 19:55 frame shows a loss that leaves $88,666 and an 11.33% drawdown. A partial win then lifts the balance to $93,127, and a further loss leaves $90,839 and 9.16%. He says the account never crossed 10%. A 10% maximum-loss rule on a $100,000 start fails at $90,000, so the $88,666 print is already through that line.',
      },
    ],
    factChecks: [
      {
        claim: 'Following the blueprint means you will never fail a challenge, because the system is 100% foolproof and guaranteed',
        check:
          'The title and the 2:01 line make that promise, with a condition that simple minimum criteria are met. The demos assume a full winning trade arrives before the account is closed. The 19:55 log prints an 11.33% drawdown, and the $50,000 log prints 10.18%. Those paths would already have failed a 10% maximum-loss rule. A later full win on the sheet does not undo a breach that has already happened.',
        status: 'overstated',
      },
      {
        claim: 'Fewer than 1% of traders reach a payout, and fewer than 0.4% reach payout number two',
        check:
          'He states both figures in the opening. The Funded Trader’s founder told Finance Magnates in March 2025 that about 1% to 2% of that firm’s clients receive a payout. FPFX Tech data reported in 2024 found that 7% of 300,000 accounts across ten firms received a payout. No firm disclosure checked here publishes the 0.4% second-payout rate. The opening figures stay with his account.',
        status: 'self-reported',
      },
      {
        claim: 'The 1-to-4 demo starts at 2% risk, and one win passes the $100,000 phase',
        check:
          'The 14:20 dashboard shows 2.00% and $2,000. The 14:50 trade log shows a win, $8,000 profit, and a $108,000 balance. That matches an 8% target and a 4R win. The same frames do not show a live market fill.',
        status: 'confirmed',
      },
      {
        claim: 'After breakeven and three losses, the next win recovers the account and passes it',
        check:
          'The 16:00 and 16:55 logs match the sheet math: balances of $100,000, $98,000, $95,500, and $92,375, then a 4.23% win of $15,625 to $108,000. He rounded the last risk to 4% and $3,900, and the last loss to about $3,000. The printed path stays above $90,000. It still uses four logged trades, and it assumes each loss falls on a separate day if a 5% daily limit applies to the starting balance.',
        status: 'confirmed',
      },
      {
        claim: 'The 6.5R example needs only about 1.2% risk, or $1,000, on the first trade',
        check:
          'At 18:36 he says 1.2% and $1,000. The 18:55 log shows 1.23% and $1,231, with an $8,000 win to $108,000. The percent is close. The dollar figure on screen is $1,231, which is 1.23% of $100,000.',
        status: 'partial',
      },
      {
        claim: 'The long mixed path never crossed a 10% drawdown, and the account was still at minus 9.16% before the final win',
        check:
          'He says the account was down 9.16% and had not breached the 10% cutoff. The 19:55 frame shows an earlier row at $88,666 and 11.33% drawdown, then a partial win and a loss that leave $90,839 and 9.16%. The later 9.16% print is on the sheet. The 11.33% row is also on the sheet, and it is through a 10% maximum-loss line measured from $100,000.',
        status: 'conflict',
      },
      {
        claim: 'The $50,000, two-trade example finishes funded at a 54% win rate',
        check:
          'The guide’s conservative card says 19 trades, a 54% win rate, and two wins. The 26:00 dashboard shows 16 trades, six losses, and a 54% win rate, with total profit and loss at $0 and the starting risk restored. The 25:58 trade log ends with a win that lifts the balance to $53,018. The phase-one target on that $50,000 account is $54,000. The same log also prints a 10.18% drawdown at $44,909.',
        status: 'conflict',
      },
      {
        claim: 'EUR/USD usually moves about 25 to 30 pips in the London open, so a 1-to-4 target is an ordinary result',
        check:
          'He uses that range to justify a four-to-five-pip stop and a 16-to-20-pip target. Yahoo Finance hourly bars for the 08:00 London hour, from November 26 to December 24, 2026, show 21 weekday ranges. The average high-low range is 15.8 pips, the median is 14.4 pips, and the largest is 28.2 pips. Several sessions stayed under 12 pips. The 25-to-30-pip figure is wider than that recent sample.',
        status: 'overstated',
      },
      {
        claim: 'His public signals gained over 60% with the 1-to-3 and 1-to-10 split',
        check:
          'In this video he says the live signals over more than one and a half years gained over 60%. The downloaded guide says the same split sits behind a 59.5% gain track record. Neither page in this review includes the trade list, dates, or account statement behind either figure.',
        status: 'self-reported',
      },
      {
        claim: 'FundedNext, Alpha Capital, FTMO, Funding Pips, and The5ers are the firms to use, and the top firms have verified payouts above $100 million',
        check:
          'He ranks those five and says the trusted firms have paid more than $100 million. The guide specifically credits FundedNext with verified payouts above $100 million. Payout Junction’s December 25, 2026 export lists FundedNext at about $379 million of blockchain-verified payouts. That supports a figure above $100 million for FundedNext. It does not verify the ranking, the private friendships, or the payout totals of the other four firms.',
        status: 'partial',
      },
      {
        claim: 'An 8% phase-one target and a one-trade pass fit the firms he recommends',
        check:
          'FundedNext’s Stellar 2-Step help page lists an 8% phase-one target, a 5% phase-two target, 5% daily loss, 10% maximum loss, and five minimum trading days in each phase. Reaching the profit target early does not finish the phase until those days are done. FTMO’s 2-Step objectives page lists a 10% challenge target, a 5% verification target, and four minimum trading days. The video’s 8% example matches FundedNext’s profit target and does not match FTMO’s 10% challenge target. A one-trade pass also leaves both firms’ minimum-day rules unfinished.',
        status: 'partial',
      },
      {
        claim: 'The free download is the same Golden Bullet tracker used in the video',
        check:
          'The video demos a v2.0 sheet with master-key inputs, a live dashboard, and a trade log. The end card shows a separate web tracker. The downloaded file Golden bullet tracker.xlsx is a different workbook. Sheet1 starts at $200,000, already marks trade 1 as a loss, and uses the 6.5 multiplier. Rows after the first trade keep copied values rather than live formulas. Sheet2 returns #NAME? and broken references. The guide describes lot size, spread, and commission. Those fields are absent from the downloaded workbook.',
        status: 'conflict',
      },
      {
        claim: 'The guide’s lot-size example turns $1,983 of risk and a 5-pip stop into 31.98 lots',
        check:
          'The guide’s position-size card shows EUR/USD, $1,983 risk, a 5-pip stop, and 31.98 lots, with commission and spread marked as included. A standard EUR/USD lot is about $10 a pip, so $1,983 divided by 5 pips is about 39.66 lots before costs. Costs would reduce the lot size, not produce 31.98. The video does not show this calculator.',
        status: 'conflict',
      },
    ],
    marketTable: [
      {
        item: 'Watch page',
        video: 'Title, Waqar Asim, and the Golden Bullet tracker link',
        record: 'Watch page id 4R6yZ1BGakM, length 1,717 seconds, published Feb 8, 2026 Pacific time',
      },
      {
        item: '1-to-4 first trade',
        video: '2% risk, $2,000, pass at $108,000',
        record: '14:20 dashboard and 14:50 log: 2.00%, $2,000, win $8,000, balance $108,000',
      },
      {
        item: '1-to-4 loss path',
        video: 'About 4% and $3,900, balance about $92,000, then funded',
        record: '16:00 and 16:55 logs: $92,375, then 4.23%, $3,906, win $15,625, balance $108,000',
      },
      {
        item: '6.5R first trade',
        video: 'Spoken 1.2% and $1,000',
        record: '18:55 log: 1.23%, $1,231, win $8,000, balance $108,000',
      },
      {
        item: 'Mixed 6.5R path',
        video: 'Down 9.16%, still inside the 10% cutoff',
        record: '19:55 log prints $88,666 and 11.33% drawdown, then later $90,839 and 9.16%',
      },
      {
        item: '$50,000 path',
        video: 'Funded after the long demo, 54% win rate',
        record: '25:58 log ends at $53,018 against a $54,000 target; 10.18% drawdown appears earlier',
      },
      {
        item: 'Downloaded tracker',
        video: 'Free companion matching the lesson',
        record: 'Golden bullet tracker.xlsx starts at $200,000; first risk 1.2308%, $2,461.54; later rows are static',
      },
      {
        item: 'EUR/USD London hour',
        video: 'About 25 to 30 pips',
        record: '21 weekday 08:00 London hours, Nov 26–Dec 24, 2026: average 15.8 pips, median 14.4',
      },
      {
        item: 'FundedNext Stellar 2-Step',
        video: '8% phase one, aggressive one-trade pass',
        record: 'Help page: 8% then 5%, 5% daily loss, 10% max loss, 5 minimum trading days per phase',
      },
      {
        item: 'FTMO 2-Step',
        video: 'Listed as a recommended firm; demo uses an 8% target',
        record: 'FTMO objectives: 10% challenge, 5% verification, 5% daily loss, 10% max loss, 4 minimum trading days',
      },
    ],
    risks: [
      'The method raises risk after losses. A further loss at the higher risk can breach the daily loss limit or the maximum drawdown, especially if more than one trade is taken on the same day.',
      'A sheet can keep calculating after a breach. The 11.33% and 10.18% prints show recovery rows that a 10% rule would already have closed.',
      'Passing the profit target in one trade does not finish every evaluation. FundedNext Stellar 2-Step requires five trading days, and FTMO 2-Step requires four.',
      'The 1-to-4 and 1-to-10 targets still need a real entry, stop, and fill. The video says it is not teaching the trade itself. A missed target turns the raised risk into a larger loss.',
      'Challenge fees are the stated downside, and they add up when many accounts are bought. A $100,000 FundedNext Stellar 2-Step is listed near $550, above the guide’s $50 to $500 fee range.',
      'The downloaded workbook can mislead a live evaluation. Later rows do not recalculate, and the second sheet contains formula errors.',
      'Evaluation profit is simulated. A passed challenge still depends on the firm’s later payout rules, and the video’s affiliate links are part of the offer around the lesson.',
    ],
    gaps: [
      {
        gap: 'A live evaluation passed with this tracker',
        why: 'Every path in the video is typed into a sheet. No broker statement, challenge dashboard, or payout receipt is shown.',
      },
      {
        gap: 'The entry rules behind the 50% or 40% win rate',
        why: 'He says he is not teaching how to trade in this video, and he points to other lessons for the setup.',
      },
      {
        gap: 'The interview set and the $100,000 to $400,000 evaluation spend',
        why: 'No names, dates, or fee records are shown for the million-dollar payout traders.',
      },
      {
        gap: 'The 59.5% or 60% signal record',
        why: 'The video and the guide cite the figure. Neither shows the underlying trade log.',
      },
      {
        gap: 'Whether win rate changes the suggested risk',
        why: 'He says a 40% win rate produces a different plan from an 80% win rate. The first-trade risks checked on screen match the target divided by the win multiplier, without a visible win-rate adjustment.',
      },
    ],
    notes: [
      'Views, likes, comments, and the 160K subscriber count were read from the YouTube page on Dec 26, 2026. The page showed 88,760 views, 3,301 likes, and 328 comments. The player title and video id matched the watch URL. Length is 1,717 seconds, which is 28:37.',
      'The analysis uses the full video. Frames at 2:30, 10:20, 14:20, 14:50, 16:00, 16:55, 18:55, 19:55, 20:35, 24:15, 25:40, 25:58, 26:00, and 26:16 were checked against the spoken figures. Chapter titles follow the video’s chapter list.',
      'The downloaded guide is the saved page The Golden Bullet Strategy, from join.wwatrading.com/golden-bullet-tracker/guide/. The downloaded tracker is Golden bullet tracker.xlsx. Both were compared with the on-screen v2.0 sheet and the web tracker shown near the end.',
      'Independent checks use FundedNext’s Stellar 2-Step help page, FTMO’s trading objectives, Payout Junction’s December 25, 2026 FundedNext payout total, Finance Magnates reports on payout rates, and Yahoo Finance EUR/USD hourly bars.',
      'This workbook page reviews a public video and the downloaded guide and tracker for study.',
    ],
  },
  {
    id: 'Wg7YE6z5NTE',
    title: 'This Stupid Simple 1 Hour Strategy Made Me $302,480',
    url: 'https://www.youtube.com/watch?v=Wg7YE6z5NTE',
    channel: 'JackTrades',
    published: 'Oct 23, 2026',
    duration: '10:40',
    views: '278,739',
    likes: '3,916',
    comments: '95',
    status: 'ready',
    summary:
      'JackTrades teaches a one-minute execution model built around a higher-timeframe candle set to 4 hours. The plan is to wait for the first wick of a new 4-hour candle, require a liquidity sweep or a higher-timeframe gap, and enter after a fair-value-gap hold and a change in the state of delivery. The title credits the method with $302,480. The lesson shows payout dashboards and live-account emails, and it uses an October 19, 2026 Nasdaq futures replay.',
    verdict:
      'The chart lesson is specific enough to replay: 4-hour candle, 1-minute entry, sweep, gap, and confirmation. The October 19 levels match public NQ prints for the first hour of the 10:00 Eastern candle. The dollar total does not settle. The title says $302,480, the close says more than $300,000 and later more than $350,000, and no frame adds the dashboards into one ledger. The Take Profit Trader email on screen is a PRO+ Development placement, with tighter live limits than a standard live account.',
    stats: [
      { label: 'Title payout claim', value: '$302,480' },
      { label: 'Later spoken total', value: 'Over $350,000' },
      { label: 'Chart', value: 'NQ1!, Oct 19, 2026' },
      { label: 'Indicator setting', value: 'PO3 timeframe, 4 hours' },
      { label: 'Predictive drawing', value: '5 contracts, 7.5R' },
      { label: 'Reactive drawing', value: 'Stop at the 4-hour low, 0.55R' },
    ],
    chapters: [
      {
        time: '0:00',
        title: 'Introduction and results',
        detail: 'Payout dashboards, live-account emails, and the $100,000 milestones',
      },
      {
        time: '1:19',
        title: 'Strategy core concepts',
        detail: 'One indicator, 4-hour candle, 1-minute execution',
      },
      {
        time: '2:28',
        title: 'Predicting price movement',
        detail: 'Bullish bias waits for the bottom wick; bearish bias waits for the top wick',
      },
      {
        time: '3:48',
        title: 'Power of three and timing',
        detail: 'Accumulation, manipulation, distribution, and the New York 4-hour open',
      },
      {
        time: '4:50',
        title: 'Market narrative and setup',
        detail: 'Bias, liquidity sweep, and the early long that fails',
      },
      {
        time: '7:19',
        title: 'Execution and confirmation',
        detail: 'Gap hold, change in the state of delivery, stop at the 4-hour low',
      },
      {
        time: '9:41',
        title: 'Scaling and final thoughts',
        detail: 'Prop-firm risk, payout totals, and the other half of the process',
      },
    ],
    overview: [
      'Jack opens with three $100,000 milestones and says the wins on screen, including student wins, came from this strategy. He says he has traded since COVID, then walks through Lucid, Take Profit Trader, Topstep, Futures Elite, Blue Guardian, and Vest dashboards. He says Lucid has him on Max status, and that he is live funded by more than five prop firms.',
      'The live-move segment shows emails from Blue Guardian, Futures Elite, My Funded Futures, Lucid, and Take Profit Trader. He says many of those firms will not let him return to simulated funding. The strategy half starts at 1:19. The only indicator is a higher-timeframe candle, searched as HTF Power of 3 or open-high-low-close. The settings panel shows Timeframe set to 4 hours, with Use NY Midnight unchecked. Execution is on the 1-minute chart.',
      'A bullish bias waits for the bottom wick of a new 4-hour candle, then looks for a long. A bearish bias waits for the top wick, then looks for a short. He maps that sequence to power of three: accumulation, manipulation, and distribution. In the New York session he says a new 4-hour candle opens 30 minutes after the cash open. The same routine can be used in the afternoon, Asia, or London if the trend is clear.',
      'Timing depends on whether price was already ranging before the candle opened. If it was, the wick can print quickly. If it was not, he says accumulation often takes about 10 to 20 minutes after the open. A wick alone is not the entry. The move has to sweep a nearby significant low or high, or tap a fair value gap on a timeframe above 1 minute. Entering on the first bounce, before that sweep, is the mistake he walks through.',
      'He says experienced traders can buy the low. On more than half of his setups he waits. The usual confirmation is a new fair value gap that holds after the manipulation, then a change in the state of delivery: a candle body close back through the start of the down leg. The safe stop sits at the 4-hour low. The target depends on the accumulation range. He says he sizes the reward to the prop-account rules, which he credits with more than $300,000 in payouts. Near the close he raises that figure to more than $350,000 and says strategy is only half the game.',
      'The description sells a Protocol Call and a free workshop, and it says the strategy has produced consecutive winning days since July 2026. The video itself is the chart lesson and the dashboard tour. It points to another video for the prop-firm half of the process.',
    ],
    strategyDefinition:
      'Trade the first wick of a new 4-hour candle on a 1-minute chart. With a bullish higher-timeframe bias, wait for price to open, sell into the bottom wick, and take liquidity below a nearby low or into a higher-timeframe gap. Enter long only after that manipulation, preferably after a new bullish gap holds and a candle body closes back above the start of the selloff. Place the stop at the 4-hour low. With a bearish bias, reverse the sequence and short after the top wick. Use the accumulation range as the first target, and adjust the reward to the prop-account limits.',
    strategySteps: [
      {
        title: 'Set the 4-hour candle beside the 1-minute chart',
        body: 'He uses one indicator, a higher-timeframe candle labeled HTF Power of 3. The settings shown at 1:58 set Timeframe to 4 hours. The chart itself stays on NQ1! at 1 minute. The candle body, upper wick, and lower wick are the map for the next move.',
        rows: [
          { label: 'Chart', value: 'NQ1!, 1 minute, CME' },
          { label: 'Indicator', value: 'PO3, timeframe 4 hours' },
          { label: 'NY Midnight option', value: 'Unchecked on the settings panel' },
        ],
      },
      {
        title: 'Take the bias from the higher timeframe',
        body: 'If the next 4-hour candle is expected to close bullish, he expects the bottom wick first and looks to buy after that wick. If the bias is bearish, he expects the top wick first and looks to sell. He says the daily-candle bias method is taught in his other videos, and this lesson treats bias as already decided.',
        rows: [
          { label: 'Bullish plan', value: 'Bottom wick first, then long' },
          { label: 'Bearish plan', value: 'Top wick first, then short' },
          { label: 'Bias source', value: 'Higher timeframe, pointed to other lessons' },
        ],
      },
      {
        title: 'Wait for the 4-hour open and the first wick',
        body: 'In New York he says the new 4-hour candle opens 30 minutes after the cash open. Price should be ranging before or just after that open. The first push against the bias is the manipulation. A range already in place can produce the wick quickly. Otherwise he allows about 10 to 20 minutes.',
        rows: [
          { label: 'New York timing', value: '4-hour candle opens 30 minutes after the cash open' },
          { label: 'Other sessions', value: 'Afternoon, Asia, and London, if the trend is clear' },
          { label: 'Late accumulation', value: 'About 10 to 20 minutes after the open' },
        ],
      },
      {
        title: 'Require a sweep or a higher-timeframe gap',
        body: 'The wick has to take liquidity. That can be a significant low or high close to price, or a fair value gap on the 5-minute, 1-hour, or 4-hour chart. A bounce that never reaches that liquidity is the early entry he says gets traders burned.',
        rows: [
          { label: 'Sweep', value: 'Significant low or high near price' },
          { label: 'Gap', value: 'Fair value gap above the 1-minute chart' },
          { label: 'Invalid early long', value: 'Bounce before the low is swept' },
        ],
      },
      {
        title: 'Enter after confirmation, with the stop at the 4-hour extreme',
        body: 'A predictive entry buys the low after the sweep. The reactive entry, which he says he uses on more than half of his setups, waits for a new gap to hold and for a change in the state of delivery. That confirmation is a body close through the candle that started the opposing leg. The stop goes at the 4-hour low on a long, or the 4-hour high on a short. The target is the other side of the accumulation range, adjusted for the prop account.',
        rows: [
          { label: 'Gap rule', value: 'New gap after the manipulation should hold' },
          { label: 'Second confirmation', value: 'Change in the state of delivery' },
          { label: 'Long stop', value: '4-hour low' },
        ],
      },
    ],
    tradeExample: [
      {
        stage: 'Setup',
        action: 'Mark the prior 4-hour range and the new candle open',
        example:
          'The replay is NQ1! on October 19, 2026. At 5:30 the developing candle is labeled with an open of 29,715.50 and a low of 29,665.50. Those two prints match the Yahoo Finance 6:00 to 10:00 Eastern 4-hour window. Price is ranging in the green box before the next candle.',
      },
      {
        stage: 'Sweep',
        action: 'Wait through the first bounce and take the later low',
        example:
          'At 7:10 price has dipped and bounced, and the low so far is 29,675.75, still above the marked liquidity. He says a long here is early. By 7:35 the candle low is 29,653.75, which matches the Yahoo low of the 10:00 Eastern hour. The predictive drawing buys that low.',
      },
      {
        stage: 'Predictive entry',
        action: 'Buy the swept low with a tight stop',
        example:
          'The 7:35 drawing shows 5 contracts, a stop of 17.50 points, a target of 131.25 points, and a reward-to-risk of 7.5. Price at 29,705 is marked with 49.25 points of open profit, which places the entry near 29,655.75. At $20 a point, 5 NQ contracts risk $1,750 to the stop.',
      },
      {
        stage: 'Reactive entry',
        action: 'Wait for the gap hold and the change in delivery',
        example:
          'At 8:10 a bullish gap is marked after the low. At 8:40 the chart is labeled for the change in the state of delivery. The 9:00 long uses a stop of 55.50 points at the 4-hour low of 29,653.75 and a first target of 30.75 points. Reward-to-risk on that drawing is 0.55. The quantity printed on the tool is 1.802.',
      },
      {
        stage: 'Exit',
        action: 'Hold the long as the 4-hour candle expands',
        example:
          'At 9:20 the target box is stretched higher while the caption says he has more than $300,000. At 9:35 the replay price is 29,887 and the candle high is 29,898.25, with the low still 29,653.75. The 4-hour candle is still open. Yahoo later prints a 29,983.50 high in the 11:00 hour and a 29,778.00 close for the 10:00 to 14:00 window.',
      },
    ],
    factChecks: [
      {
        claim: 'The strategy made him $302,480',
        check:
          'The title uses $302,480. The opening cards say the first, second, and third $100,000. At 9:16 he says more than $300,000. At 9:47 he says more than $350,000. The dashboards show paid rows, and no frame prints a combined total of $302,480.',
        status: 'conflict',
      },
      {
        claim: 'The lesson is a 1-hour strategy',
        check:
          'The title says 1 Hour Strategy. The spoken rules and the settings panel set the higher-timeframe candle to 4 hours, with entries on the 1-minute chart.',
        status: 'conflict',
      },
      {
        claim: 'He is on Lucid Max status and live funded by more than five prop firms',
        check:
          'The Lucid payout table shows paid rows from August 4 through October 4, 2026, including $6,578.52 approved on October 4. The table does not label Max status. Lucid publishes LucidMaxx as an invite-only status. The video shows live-move emails from five firms.',
        status: 'partial',
      },
      {
        claim: 'Blue Guardian, Futures Elite, My Funded Futures, Lucid, and Take Profit Trader moved him to live',
        check:
          'The frames show a Blue Guardian live-allocation email dated October 19, 2026, a Futures Elite live-program email dated October 7, a My Funded Futures live-promotion email, and a Lucid Live email. The Take Profit Trader email prepares a PRO+ Development account. Take Profit Trader says that account still trades live capital, with smaller size, a daily loss limit, and a smaller drawdown than standard PRO+.',
        status: 'partial',
      },
      {
        claim: 'A new 4-hour candle opens 30 minutes after the New York cash open',
        check:
          'The October 19 replay uses a candle that opens at 10:00 Eastern, 30 minutes after the 9:30 cash open. The prior candle open of 29,715.50 and low of 29,665.50 match Yahoo hourly bars aggregated from 6:00 to 10:00 Eastern.',
        status: 'confirmed',
      },
      {
        claim: 'The annotated candle high, low, and close are the 4-hour candle',
        check:
          'At 1:52 the candle is labeled high 29,869, low 29,653.75, open 29,711.75, and close 29,841.25. Yahoo NQ=F prints the same high and low on the 10:00 Eastern hour, with open 29,711.00 and close 29,841.75. That hour is only the first hour of the 10:00 to 14:00 candle. The later 4-hour high on Yahoo is 29,983.50.',
        status: 'partial',
      },
      {
        claim: 'The reactive long uses a safe stop at the 4-hour low',
        check:
          'The 9:00 drawing places the stop at 29,653.75, the low marked on the candle and the Yahoo low of the 10:00 hour. The first target on that drawing is only 30.75 points, so the printed reward-to-risk is 0.55.',
        status: 'confirmed',
      },
      {
        claim: 'Live funding at this level is a top 0.1 percent result',
        check:
          'He calls five live moves a top 0.1 percent statistic. No firm page checked here publishes a 0.1 percent live-funding rate. Topstep 2025 figures cited by TradingIsAJob say 0.71 percent of Express Funded traders were moved to a live account. Those rates use different denominators.',
        status: 'self-reported',
      },
      {
        claim: 'The Take Profit Trader page shows a long run of successful withdrawals',
        check:
          'The 0:42 frame shows the name JACK GRETZEMA, a wallet balance of $0.60, and page 1 of withdrawal requests. Ten succeeded rows from May 6 to June 11, 2026 sum to $49,909. The pager shows pages 2 and 3, which the video does not total.',
        status: 'partial',
      },
      {
        claim: 'The Topstep page is part of the payout proof',
        check:
          'The 0:44 frame shows finalized Express payouts, including $5,000 requests with a $4,470 payout amount, dated in February 2026. A banner says the account is enrolled in the Responsible Trader Program. Topstep describes that program as a restriction path with a daily loss limit and a consistency payout rule. He does not list Topstep among the five live moves.',
        status: 'partial',
      },
      {
        claim: 'The video is the October 23, 2026 JackTrades upload',
        check:
          'The watch page video id matches Wg7YE6z5NTE. The player title matches the workbook title. Duration is 640 seconds, which is 10:40. The page showed 278,739 views, 3,916 likes, 95 comments, and 35.1K subscribers. The publish timestamp is October 23, 2026, Pacific time.',
        status: 'confirmed',
      },
    ],
    marketTable: [
      {
        item: 'Episode identity',
        video: 'JackTrades lesson on the 1-hour strategy',
        record: 'Watch page id Wg7YE6z5NTE, duration 10:40, published Oct 23, 2026 Pacific time',
      },
      {
        item: 'Payout total',
        video: 'Title $302,480; speech over $300,000, then over $350,000',
        record: 'Dashboards show paid rows; no combined ledger of $302,480 is printed',
      },
      {
        item: 'Higher timeframe',
        video: 'Title says 1 hour; lesson and settings say 4 hours',
        record: 'Settings panel at 1:58 shows PO3 timeframe 4 hours',
      },
      {
        item: 'October 19 candle',
        video: 'High 29,869, low 29,653.75, close 29,841.25',
        record: 'Yahoo 10:00 ET hour: high 29,869, low 29,653.75, close 29,841.75',
      },
      {
        item: 'Finished 4-hour window',
        video: 'Replay at 9:35 still open, high 29,898.25',
        record: 'Yahoo 10:00 to 14:00 ET: high 29,983.50, close 29,778.00',
      },
      {
        item: 'Prior 4-hour candle',
        video: 'Open 29,715.50, low 29,665.50',
        record: 'Yahoo 6:00 to 10:00 ET: open 29,715.50, low 29,665.50, high 29,807.00',
      },
      {
        item: 'Take Profit Trader live move',
        video: 'Moved to live',
        record: 'On-screen email: PRO+ Development, live capital with tighter limits',
      },
      {
        item: 'Topstep dashboard',
        video: 'Payout history in the results tour',
        record: 'Banner: enrolled in the Responsible Trader Program',
      },
    ],
    risks: [
      'NQ is a leveraged futures contract. A stop at the 4-hour low can still be hit, and a fast move can fill beyond that stop. Five contracts on the predictive drawing risk $1,750 for a 17.50-point stop.',
      'The first bounce can look like the wick and still fail. He shows that early long as the mistake, because the low below price has not been swept.',
      'The reactive drawing on this example has a reward-to-risk of 0.55. A high win rate would be required for that first target to carry the stop distance, and the video does not show that win rate.',
      'Bias is left to other lessons. A wrong higher-timeframe bias puts the trader on the wrong wick of the 4-hour candle.',
      'The 4-hour candle is still forming while the entry is taken. The October 19 replay high at 9:35 is 29,898.25, and the later public high for that window is 29,983.50. A target taken early can leave the rest of the candle unfinished.',
      'Prop payouts are not the same as a live brokerage statement. Several dashboards show simulated funded payouts, and the live emails are screenshots inside the video.',
      'Live placement can come with tighter rules. The Take Profit Trader email is PRO+ Development, and the Topstep page shows the Responsible Trader Program banner.',
      'The description and the end of the video point to a paid call, a workshop, and another lesson. Those offers sit beside the payout claims.',
      'The description says results are not typical and that trading is risky. Student payout messages in the opening frames are individual screenshots.',
    ],
    gaps: [
      {
        gap: 'A combined payout ledger of $302,480',
        why: 'The dashboards show separate paid rows and certificates. The video never adds them to the title figure, and the spoken totals change from $300,000 to $350,000.',
      },
      {
        gap: 'A Lucid Max status screen',
        why: 'He says he is on Lucid Max status. The payout history on screen lists paid amounts and does not show that status label.',
      },
      {
        gap: 'The finished October 19 four-hour close',
        why: 'The annotated levels match the first hour of the 10:00 candle. The replay stops while that candle is still developing, before the later 29,983.50 high.',
      },
      {
        gap: 'The daily bias rules',
        why: 'He says bias comes from daily candles and points to other videos. This lesson does not define the bullish or bearish filter.',
      },
      {
        gap: 'The July 2026 winning-day streak',
        why: 'The description says the strategy produced consecutive winning days since July 2026. The video does not show a day-by-day log.',
      },
      {
        gap: 'Student payout proof beyond the opening screenshots',
        why: 'The open shows student charts and payout messages. No student account, date range, or summed result is audited in the lesson.',
      },
    ],
    notes: [
      'Views, likes, comments, and the 35.1K subscriber count were read from the YouTube page on Dec 31, 2026. The page showed 278,739 views, 3,916 likes, and 95 comments. The player title and video id matched the watch URL. Length is 640 seconds, which is 10:40.',
      'The analysis uses the full video. Frames were checked at 0:04, 0:12, 0:20, 0:32, 0:39, 0:42, 0:44, 0:48, 0:50, 0:58, 1:00, 1:03, 1:05, 1:07, 1:52, 1:58, 2:08, 2:35, 3:15, 4:15, 4:40, 5:30, 6:10, 6:40, 7:10, 7:35, 8:10, 8:40, 9:00, 9:20, 9:35, and 10:25. Chapter titles follow the video chapter list. The transcript was read from the YouTube transcript panel.',
      'The Take Profit Trader page shows the name JACK GRETZEMA. Independent checks use Yahoo Finance NQ=F hourly bars for October 19, 2026, Lucid Trading help pages on LucidMaxx and live accounts, the Take Profit Trader PRO+ Development help page, the Topstep Responsible Trading Program help page, and TradingIsAJob figures for Topstep 2025 live-account rates.',
      'This workbook page reviews a public video for study.',
    ],
  },
]
