import sys
sys.stdout.reconfigure(encoding="utf-8")

# Step 1: Read existing intact content
with open("Vue/src/App.vue", "r", encoding="utf-8") as f:
    existing = f.read()

# Step 2: Build missing sections
# SECTION A: Template
template = '''<template>
  <div id="app">
    <main class="app-shell">
      <header class="topbar">
        <button class="brand" type="button" @click="goHome">
          <span class="brand-mark">$</span>
          <span>百万箱子</span>
        </button>
        <div class="topbar-meta" v-if="view !== \'home\'">
          <span>{{ modeTitle }}</span>
          <button v-if="view === \'singleGame\' || view === \'multiRoom\'" class="ghost-button small" type="button" @click="showLargeScreen = true">大屏幕</button>
          <button class="ghost-button small" type="button" @click="goHome">返回主页</button>
        </div>
      </header>

      <section v-if="view === \'home\'" class="home-grid">
        <div class="mode-panel single-panel">
          <div>
            <p class="eyebrow">单人模式</p>
            <h1>选中你的筹码箱，和裁判谈判到底</h1>
          </div>
          <button class="primary-button" type="button" @click="startSingle">开始单人游戏</button>
        </div>
        <div class="mode-panel multi-panel">
          <div>
            <p class="eyebrow">多人模式</p>
            <h1>创建或加入房间，轮流开箱报价</h1>
          </div>
          <button class="secondary-button" type="button" @click="view = \'multiLobby\'">进入多人模式</button>
        </div>
      </section>

      <section v-if="view === \'multiLobby\'" class="lobby-layout">
        <div class="setup-panel">
          <p class="eyebrow">创建房间</p>
          <div class="form-grid">
            <label>昵称<input v-model.trim="multiForm.nickname" maxlength="16" placeholder="输入昵称"></label>
            <label>房间号<input v-model.trim="multiForm.code" inputmode="numeric" maxlength="4" placeholder="留空自动生成"></label>
            <label>参与人数<select v-model.number="multiForm.people"><option v-for="count in peopleOptions" :key="count" :value="count">{{ count }}人</option></select></label>
            <label>第一轮每人开箱<select v-model.number="multiForm.first"><option v-for="count in firstOptions" :key="count" :value="count">{{ count }}个</option></select></label>
          </div>
          <button class="primary-button full" type="button" @click="createRoom">创建房间</button>
        </div>
        <div class="setup-panel">
          <p class="eyebrow">加入房间</p>
          <div class="form-grid one-col">
            <label>昵称<input v-model.trim="joinForm.nickname" maxlength="16" placeholder="输入昵称"></label>
            <label>房间号<input v-model.trim="joinForm.code" inputmode="numeric" maxlength="4" placeholder="四位房间号"></label>
          </div>
          <button class="secondary-button full" type="button" @click="joinRoom">加入房间</button>
        </div>
      </section>

      <section v-if="view === \'singleGame\' && singleGame" class="game-layout">
        <div class="board-area">
          <div class="status-strip">
            <div><span class="label">阶段</span><strong>{{ phaseLabel(singleGame.phase) }}</strong></div>
            <div><span class="label">轮次</span><strong>{{ singleGame.round || \'-\' }}</strong></div>
            <div><span class="label">筹码箱</span><strong>{{ singleGame.selectedBoxId ? singleGame.selectedBoxId + \'号\' : \'未选择\' }}</strong></div>
            <div><span class="label">到手金额</span><strong>{{ singleGame.receivedAmount == null ? \'-\' : money(singleGame.receivedAmount) }}</strong></div>
          </div>
          <AmountBoard :amounts="singleGame.amountBoard" large />
          <div class="box-grid single-box-grid">
            <button v-for="box in singleGame.boxes" :key="box.id" class="box-tile" :class="boxClass(box)" type="button" :disabled="!canClickSingleBox(box)" @click="handleSingleBox(box)">
              <span class="box-number"><img class="chest-icon" :src="chestIcon" alt=""><strong>{{ box.id }}</strong></span>
              <span class="box-amount">{{ box.amount == null ? \'未知\' : money(box.amount) }}</span>
              <span v-if="box.selectedBy" class="box-owner">{{ box.selectedBy }}</span>
            </button>
          </div>
        </div>
        <aside class="side-stack">
          <JudgePanel :phase="singleGame.phase" :rounds="singleGame.rounds" :current-offer="singleGame.currentOffer" :hide-actions="showOfferModal" :disabled="loading" @accept="decideSingle(true)" @reject="decideSingle(false)" />
          <HistoryPanel v-if="singleGame.phase === \'finished\'" :game="singleGame" />
        </aside>
      </section>

      <section v-if="view === \'multiRoom\' && room" class="game-layout">
        <div class="board-area">
          <div class="status-strip">
            <div><span class="label">房间</span><strong>{{ room.code }}</strong></div>
            <div><span class="label">阶段</span><strong>{{ phaseLabel(room.phase) }}</strong></div>
            <div><span class="label">人数</span><strong>{{ room.players.length }}/{{ room.people }}</strong></div>
            <div><span class="label">当前行动</span><strong>{{ currentTurnText }}</strong></div>
          </div>
          <AmountBoard :amounts="room.amountBoard" large />
          <div class="box-grid multi-box-grid">
            <button v-for="box in room.boxes" :key="box.id" class="box-tile" :class="boxClass(box)" type="button" :disabled="!canClickMultiBox(box)" @click="handleMultiBox(box)">
              <span class="box-number"><img class="chest-icon" :src="chestIcon" alt=""><strong>{{ box.id }}</strong></span>
              <span class="box-amount">{{ box.amount == null ? \'未知\' : money(box.amount) }}</span>
              <span v-if="box.selectedBy" class="box-owner">{{ box.selectedBy }}</span>
            </button>
          </div>
        </div>
        <aside class="side-stack">
          <PlayerPanel :players="room.players" />
          <JudgePanel :phase="room.phase" :rounds="room.rounds" :hide-actions="showOfferModal" :current-offer="you ? you.currentOffer : null" :disabled="loading || !canDecideMulti" :decision-note="multiDecisionNote" @accept="decideMulti(true)" @reject="decideMulti(false)" />
          <RoomLog :logs="room.logs" />
          <LeaderBoard :players="room.players" />
          <HistoryPanel v-if="room.phase === \'finished\'" :game="room" multi />
        </aside>
      </section>

      <OfferModal v-if="showOfferModal" :amount="activeOfferAmount" :title="offerModalTitle" :note="offerModalNote" :disabled="loading" :actionable="offerModalActionable" @accept="acceptActiveOffer" @reject="rejectActiveOffer" />

      <p v-if="message" class="toast" role="status">{{ message }}</p>

      <section v-if="showLargeScreen" class="large-screen-overlay" @click.self="showLargeScreen = false">
        <header class="large-screen-header">
          <span class="large-screen-title">金额大屏</span>
          <span class="large-screen-subtitle">{{ activeAmounts.filter(item => !item.opened).length }}个未公布</span>
          <button class="large-screen-close" type="button" @click="showLargeScreen = false">关闭</button>
        </header>
        <div class="large-screen-grid">
          <span v-for="item in activeAmounts" :key="item.key" class="large-screen-chip" :class="{ dimmed: item.opened }">{{ money(item.amount) }}</span>
        </div>
      </section>

    </main>
  </div>
</template>'''

# SECTION B: Script header + components + export default header
script_header = '''<script>
import coinIcon from './assets/coin.svg'
import chestIcon from './assets/chest.svg'

const AmountBoard = {
  name: 'AmountBoard',
  props: {
    amounts: { type: Array, required: true },
    large: { type: Boolean, default: false }
  },
  methods: { money },
  template: \`
    <section class="info-panel amount-panel" :class="{ \'large-screen\': large }">
      <div class="panel-title">
        <span>金额大屏</span>
        <strong>{{ amounts.filter(item => !item.opened).length }}个未公布</strong>
      </div>
      <div class="amount-grid">
        <span v-for="item in amounts" :key="item.key || item.amount" class="amount-chip" :class="{ dimmed: item.opened }">
          <img class="coin-icon" :src="coinIcon" alt="">
          <span>{{ money(item.amount) }}</span>
        </span>
      </div>
    </section>
  \`
}

const OfferModal = {
  name: 'OfferModal',
  props: {
    amount: { type: Number, default: null },
    title: { type: String, required: true },
    note: { type: String, default: \'\' },
    disabled: { type: Boolean, default: false },
    actionable: { type: Boolean, default: true }
  },
  emits: ['accept', 'reject'],
  data() { return { coinIcon } },
  methods: { money },
  template: \`
    <div class="modal-backdrop">
      <section class="offer-modal" role="dialog" aria-modal="true" aria-labelledby="offer-title">
        <p class="eyebrow">裁判报价</p>
        <h2 id="offer-title">{{ title }}</h2>
        <div class="offer-amount">
          <img class="coin-icon" :src="coinIcon" alt="">
          <span>{{ amount == null ? \'-\' : money(amount) }}</span>
        </div>
        <p class="offer-note">{{ note }}</p>
        <div class="offer-modal-actions" v-if="actionable">
          <button class="primary-button" type="button" :disabled="disabled" @click="$emit(\'accept\')">同意出售</button>
          <button class="ghost-button" type="button" :disabled="disabled" @click="$emit(\'reject\')">拒绝，进入下一轮</button>
        </div>
        <div class="offer-waiting" v-else>等待其他玩家选择</div>
      </section>
    </div>
  \`
}

const JudgePanel = {
  name: 'JudgePanel',
  props: {
    phase: { type: String, required: true },
    rounds: { type: Array, required: true },
    currentOffer: { type: Number, default: null },
    disabled: { type: Boolean, default: false },
    decisionNote: { type: String, default: \'\' },
    hideActions: { type: Boolean, default: false }
  },
  emits: ['accept', 'reject'],
  methods: {
    money,
    openedText(round) {
      if (!round || !round.opened || !round.opened.length) return \'暂无开箱\'
      return round.opened.map(item => \`\${item.boxId}号 \${money(item.amount)}\`).join(\' / \')
    }
  },
  template: \`
    <section class="info-panel judge-panel">
      <div class="panel-title">
        <span>裁判报价</span>
        <strong>{{ currentOffer == null ? \'-\' : money(currentOffer) }}</strong>
      </div>
      <div class="offer-actions" v-if="phase === \'offer\' && !hideActions">
        <button class="primary-button" type="button" :disabled="disabled" @click="$emit(\'accept\')">出售</button>
        <button class="ghost-button" type="button" :disabled="disabled" @click="$emit(\'reject\')">不出售</button>
      </div>
      <p v-if="decisionNote" class="note">{{ decisionNote }}</p>
      <div class="round-list">
        <article v-for="round in rounds" :key="round.round" class="round-card">
          <div>
            <strong>第{{ round.round }}轮</strong>
            <span>{{ round.offer == null && (!round.offers || !round.offers.length) ? \'等待报价\' : \'已报价\' }}</span>
          </div>
          <p>{{ openedText(round) }}</p>
          <em v-if="round.offer != null">{{ money(round.offer) }}</em>
          <em v-else-if="round.offers && round.offers.length">{{ money(round.offers[0].amount) }}</em>
        </article>
      </div>
    </section>
  \`
}

const PlayerPanel = {
  name: 'PlayerPanel',
  props: { players: { type: Array, required: true } },
  methods: { money },
  template: \`
    <section class="info-panel player-panel">
      <div class="panel-title">
        <span>玩家窗口</span>
        <strong>{{ players.length }}</strong>
      </div>
      <div class="player-list">
        <article v-for="player in players" :key="player.code" class="player-row" :class="{ you: player.isYou }">
          <div class="player-main">
            <strong>{{ player.code }}</strong>
            <span>{{ player.nickname }}</span>
            <em v-if="player.isYou">自己</em>
          </div>
          <div class="player-meta">
            <span>筹码箱：{{ player.selectedBoxId ? player.selectedBoxId + \'号\' : player.hasPendingChoice ? \'判定中\' : \'未选择\' }}</span>
            <span>金额：{{ money(player.balance) }}</span>
            <span>状态：{{ player.status === \'sold\' ? \'已出售\' : \'游戏中\' }}</span>
            <span>历史：{{ player.openedHistory.length ? player.openedHistory.join(\', \') : \'-\' }}</span>
          </div>
        </article>
      </div>
    </section>
  \`
}

const RoomLog = {
  name: 'RoomLog',
  props: { logs: { type: Array, required: true } },
  template: \`
    <section class="info-panel log-panel">
      <div class="panel-title">
        <span>房间记录</span>
        <strong>{{ logs.length }}</strong>
      </div>
      <div class="log-list">
        <p v-for="(log, index) in logs.slice().reverse()" :key="index">{{ log }}</p>
      </div>
    </section>
  \`
}

const HistoryPanel = {
  name: 'HistoryPanel',
  props: {
    game: { type: Object, required: true },
    multi: { type: Boolean, default: false }
  },
  methods: {
    money,
    formatSeconds(seconds) {
      const min = Math.floor(seconds / 60)
      const sec = seconds % 60
      return \`\${min}分\${sec}秒\`
    }
  },
  computed: {
    playerSummary() {
      if (!this.multi) {
        return [
          \`筹码箱：\${this.game.selectedBoxId}号\`,
          \`实际到手：\${money(this.game.receivedAmount || 0)}\`,
          \`箱内金额：\${money(this.game.selectedAmount || 0)}\`
        ]
      }
      return this.game.players.map(player => {
        const mark = player.isYou ? \'（自己）\' : \'\'
        return \`\${player.code}\${mark} \${player.nickname}：\${player.selectedBoxId || \'-\'}号，实际到手\${money(player.receivedAmount || 0)}\`
      })
    }
  },
  template: \`
    <section class="info-panel history-panel">
      <div class="panel-title">
        <span>结算记录</span>
        <strong>{{ formatSeconds(game.playedSeconds || 0) }}</strong>
      </div>
      <div class="summary-list">
        <p v-for="item in playerSummary" :key="item">{{ item }}</p>
      </div>
      <div class="settlement-list">
        <p v-for="item in game.settlementSequence" :key="item.step + \'-\' + item.boxId + \'-\' + (item.player || \'\')">{{ item.player || item.opener || \'玩家\' }} 开启{{ item.boxId }}号箱，金额{{ money(item.amount) }}</p>
      </div>
    </section>
  \`
}

const LeaderBoard = {
  name: 'LeaderBoard',
  props: { players: { type: Array, required: true } },
  methods: {
    money,
    openedSummary(player) {
      if (!player.openedHistory || !player.openedHistory.length) return \'-\'
      return player.openedHistory.join(\'\u2192\')
    }
  },
  computed: {
    sortedPlayers() {
      return [...this.players].sort((a, b) => (b.balance || 0) - (a.balance || 0))
    }
  },
  template: \`
    <section class="info-panel leaderboard-panel">
      <div class="panel-title">
        <span>排行榜</span>
        <strong>{{ players.filter(p => p.status === \'sold\' || p.status === \'active\').length }}</strong>
      </div>
      <div class="leaderboard-list">
        <article v-for="player in sortedPlayers" :key="player.code" class="leaderboard-row" :class="{ you: player.isYou }">
          <div class="leaderboard-rank">{{ player.seat }}</div>
          <div class="leaderboard-info">
            <span class="leaderboard-code">{{ player.code }}</span>
            <span class="leaderboard-nickname">{{ player.nickname }}</span>
          </div>
          <div class="leaderboard-amount">{{ money(player.balance) }}</div>
          <div class="leaderboard-history">{{ openedSummary(player) }}</div>
        </article>
      </div>
    </section>
  \`
}

function money(value) {
  if (value == null || Number.isNaN(Number(value))) return \'-\'
  const normalized = String(Math.trunc(Number(value)))
  const sign = normalized.startsWith(\'-\') ? \'-\' : \'\'
  const digits = sign ? normalized.slice(1) : normalized
  const groups = []
  for (let index = digits.length; index > 0; index -= 4) {
    groups.unshift(digits.slice(Math.max(0, index - 4), index))
  }
  return \`\${sign}\${groups.join(\',\')} 元\`
}
'''

print(f"Template length: {len(template)}")
print(f"Script header length: {len(script_header)}")
print(f"Existing length: {len(existing)}")

# Write the complete file
new_content = template + '\n' + script_header + '\n' + existing

with open("Vue/src/App.vue", "w", encoding="utf-8", newline="\n") as f:
    f.write(new_content)

print(f"Wrote complete file: {len(new_content)} bytes")
print("Done!")
