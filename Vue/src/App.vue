<template>
  <div id="app">
    <main class="app-shell">
      <header class="topbar">
        <button class="brand" type="button" @click="goHome">
          <span class="brand-mark">$</span>
          <span>百万箱子</span>
        </button>
        <div class="topbar-meta" v-if="view !== 'home'">
          <span>{{ modeTitle }}</span>
          <button
            v-if="view === 'singleGame' || view === 'multiRoom'"
            class="ghost-button small"
            type="button"
            @click="showLargeScreen = true"
          >
            大屏幕
          </button>
          <button class="ghost-button small" type="button" @click="showHistory">
            历史
          </button>
          <button
            v-if="view === 'singleGame'"
            class="ghost-button small"
            type="button"
            @click="restartGame"
          >
            再来一局
          </button>
          <button
            v-if="
              view === 'multiRoom' &&
              room &&
              room.phase === 'finished' &&
              you &&
              you.seat === 1 &&
              !room.nextRoundReady
            "
            class="ghost-button small"
            type="button"
            @click="openNextRound"
          >
            开启下一轮
          </button>
          <button
            v-if="
              view === 'multiRoom' &&
              room &&
              room.phase === 'finished' &&
              you &&
              you.seat !== 1 &&
              room.nextRoundReady
            "
            class="ghost-button small"
            type="button"
            @click="joinNextRound"
          >
            进入下一轮
          </button>
          <button
            v-if="view === 'multiRoom' && room && room.phase === 'finished'"
            class="ghost-button small"
            type="button"
            @click="showLeaderboardModal = true"
          >
            排行榜
          </button>
          <button class="ghost-button small" type="button" @click="goHome">
            返回首页
          </button>
        </div>
      </header>

      <section v-if="view === 'home'" class="home-grid">
        <div class="mode-panel single-panel">
          <div>
            <p class="eyebrow">单人模式</p>
            <h1>选中你的密码箱，和裁判谈判到底</h1>
          </div>
          <button class="primary-button" type="button" @click="startSingle">
            开始单人游戏
          </button>
        </div>
        <div class="mode-panel multi-panel">
          <div>
            <p class="eyebrow">多人模式</p>
            <h1>创建或加入房间，轮流开箱报价</h1>
          </div>
          <button
            class="secondary-button"
            type="button"
            @click="view = 'multiLobby'"
          >
            进入多人模式
          </button>
        </div>
      </section>

      <section v-if="view === 'multiLobby'" class="lobby-layout">
        <div class="setup-panel">
          <p class="eyebrow">创建房间</p>
          <div class="form-grid">
            <label
              >昵称<input
                v-model.trim="multiForm.nickname"
                maxlength="16"
                placeholder="输入昵称"
            /></label>
            <label
              >房间号：<input
                v-model.trim="multiForm.code"
                inputmode="numeric"
                maxlength="4"
                placeholder="留空自动生成"
            /></label>
            <label
              >参与人数<select v-model.number="multiForm.people">
                <option
                  v-for="count in peopleOptions"
                  :key="count"
                  :value="count"
                >
                  {{ count }}人
                </option>
              </select></label
            >
            <label
              >第一轮每人开箱<select v-model.number="multiForm.first">
                <option
                  v-for="count in firstOptions"
                  :key="count"
                  :value="count"
                >
                  {{ count }}个
                </option>
              </select></label
            >
          </div>
          <button class="primary-button full" type="button" @click="createRoom">
            创建房间
          </button>
        </div>
        <div class="setup-panel">
          <p class="eyebrow">加入房间</p>
          <div class="form-grid one-col">
            <label
              >昵称<input
                v-model.trim="joinForm.nickname"
                maxlength="16"
                placeholder="输入昵称"
            /></label>
            <label
              >房间号：<input
                v-model.trim="joinForm.code"
                inputmode="numeric"
                maxlength="4"
                placeholder="四位房间号"
            /></label>
          </div>
          <button class="secondary-button full" type="button" @click="joinRoom">
            加入房间
          </button>
        </div>
      </section>

      <section v-if="view === 'singleGame' && singleGame" class="game-layout">
        <div class="board-area">
          <div class="status-strip">
            <div>
              <span class="label">阶段</span
              ><strong>{{ phaseLabel(singleGame.phase) }}</strong>
            </div>
            <div
              v-if="
                singleGame.phase === 'open_boxes' && singleGame.currentRound
              "
              class="remaining-count"
            >
              <span class="label">剩余</span
              ><strong>{{
                singleGame.currentRound.target -
                singleGame.currentRound.opened.length
              }}</strong>
            </div>
            <div>
              <span class="label">轮次</span
              ><strong>{{ singleGame.round || "-" }}</strong>
            </div>
            <div>
              <span class="label">密码箱</span
              ><strong>{{
                singleGame.selectedBoxId
                  ? singleGame.selectedBoxId + "号"
                  : "未选择"
              }}</strong>
            </div>
            <div>
              <span class="label">到手金额</span
              ><strong>{{
                singleGame.receivedAmount == null
                  ? "-"
                  : money(singleGame.receivedAmount)
              }}</strong>
            </div>
          </div>
          <AmountBoard :amounts="singleGame.amountBoard" large />
          <div class="box-grid single-box-grid">
            <button
              v-for="box in singleGame.boxes"
              :key="box.id"
              class="box-tile"
              :class="boxClass(box)"
              type="button"
              :disabled="!canClickSingleBox(box)"
              @click="handleSingleBox(box)"
            >
              <span class="box-number"
                ><img class="chest-icon" :src="chestIcon" alt="" /><strong>{{
                  box.id
                }}</strong></span
              >
              <span class="box-amount">{{
                box.amount == null ? "未知" : money(box.amount)
              }}</span>
              <span v-if="box.selectedBy" class="box-owner">{{
                box.selectedBy
              }}</span>
            </button>
          </div>
        </div>
        <aside class="side-stack">
          <JudgePanel
            :phase="singleGame.phase"
            :rounds="singleGame.rounds"
            :current-offer="singleGame.currentOffer"
            :hide-actions="showOfferModal"
            :disabled="loading"
            @accept="decideSingle(true)"
            @reject="decideSingle(false)"
          />
          <HistoryPanel
            v-if="singleGame.phase === 'finished'"
            :game="singleGame"
          />
        </aside>
      </section>

      <section v-if="view === 'multiRoom' && room" class="game-layout">
        <div class="board-area">
          <div class="status-strip">
            <div>
              <span class="label">房间</span><strong>{{ room.code }}</strong>
            </div>
            <div>
              <span class="label">阶段</span
              ><strong>{{ phaseLabel(room.phase) }}</strong>
            </div>
            <div
              v-if="room.phase === 'open_boxes' && room.currentRound"
              class="remaining-count"
            >
              <span class="label">剩余</span
              ><strong>{{
                (room.currentRound.quota || 0) * (room.players.length || 1) -
                room.currentRound.opened.length
              }}</strong>
            </div>
            <div
              v-if="
                room.phase === 'open_boxes' &&
                room.currentTurn &&
                room.currentTurn.isYou
              "
              class="your-turn"
            >
              轮到你了！
            </div>
            <div>
              <span class="label">人数</span
              ><strong>{{ room.players.length }}/{{ room.people }}</strong>
            </div>
            <div>
              <span class="label">当前行动</span
              ><strong>{{ currentTurnText }}</strong>
            </div>
            <div
              v-if="room.phase === 'finished' && room.nextRoundReady"
              style="
                grid-column: 1/-1;
                padding: 8px;
                background: rgba(29, 93, 115, 0.1);
                border-radius: 6px;
                text-align: center;
                font-size: 13px;
                color: #1d5d73;
                font-weight: 700;
              "
            >
              下一轮已开启，等待
              {{ room.players.length - (room.nextRoundPlayers || []).length }}
              名玩家确认...
            </div>
          </div>
          <AmountBoard :amounts="room.amountBoard" large />
          <div
            v-if="room.phase === 'choose_box'"
            style="text-align: center; margin-bottom: 10px; padding: 10px 0"
          >
            <button
              v-if="canBecomeJudge()"
              class="ghost-button"
              type="button"
              @click="chooseJudge"
            >
              ⚖️ 做裁判（本局不选箱子）
            </button>
            <span
              v-else-if="you && you.isJudge"
              style="color: #1d5d73; font-weight: 800; font-size: 14px"
              >⚖️ 你已选择做裁判</span
            >
            <span
              v-else-if="you && you.hasPendingChoice"
              style="color: #65737c; font-size: 13px"
              >已提交选择，等待结算...</span
            >
          </div>
          <div class="box-grid multi-box-grid">
            <button
              v-for="box in room.boxes"
              :key="box.id"
              class="box-tile"
              :class="boxClass(box)"
              type="button"
              :disabled="!canClickMultiBox(box)"
              @click="handleMultiBox(box)"
            >
              <span class="box-number"
                ><img class="chest-icon" :src="chestIcon" alt="" /><strong>{{
                  box.id
                }}</strong></span
              >
              <span class="box-amount">{{
                box.amount == null ? "未知" : money(box.amount)
              }}</span>
              <span v-if="box.selectedBy" class="box-owner">{{
                box.selectedBy
              }}</span>
            </button>
          </div>
        </div>
        <aside class="side-stack">
          <PlayerPanel :players="room.players" />
          <JudgePanel
            :phase="room.phase"
            :rounds="room.rounds"
            :hide-actions="showOfferModal"
            :current-offer="you ? you.currentOffer : null"
            :disabled="loading || !canDecideMulti"
            :decision-note="multiDecisionNote"
            @accept="decideMulti(true)"
            @reject="decideMulti(false)"
          />
          <RoomLog :logs="room.logs" />
          <LeaderBoard :players="room.players" />
          <HistoryPanel v-if="room.phase === 'finished'" :game="room" multi />
        </aside>
      </section>

      <section v-if="view === 'history'" class="history-layout">
        <div class="history-header">
          <h2>历史记录</h2>
          <button class="ghost-button small" type="button" @click="goHome">
            返回
          </button>
        </div>
        <div v-if="history.length === 0" class="history-empty">
          暂无对局记录
        </div>
        <article
          v-for="g in history"
          :key="g.id"
          class="history-card"
          @click="selectedHistoryId = selectedHistoryId === g.id ? null : g.id"
        >
          <div class="history-card-header">
            <div>
              <span class="history-date">{{ g.date }}</span>
              <span class="history-duration">{{
                formatSeconds(g.playedSeconds)
              }}</span>
            </div>
            <div
              class="history-result"
              :class="{ sold: g.sold, 'not-sold': !g.sold }"
            >
              {{ g.sold ? "出售" : "自留" }} {{ money(g.receivedAmount) }}
            </div>
          </div>
          <div class="history-card-meta">
            <span>选箱: {{ g.selectedBoxId }}号</span>
            <span>箱内: {{ money(g.selectedAmount) }}</span>
          </div>
          <div v-if="selectedHistoryId === g.id" class="history-card-detail">
            <div class="history-rounds">
              <div v-for="r in g.rounds" :key="r.round" class="history-round">
                <div class="history-round-title">第{{ r.round }}轮</div>
                <div class="history-round-boxes">
                  <span
                    v-for="item in r.opened"
                    :key="item.boxId"
                    class="history-box"
                    >{{ item.boxId }}号{{ money(item.amount) }}</span
                  >
                </div>
                <div v-if="r.offer != null" class="history-round-offer">
                  裁判报价: {{ money(r.offer) }}
                </div>
              </div>
            </div>
            <div
              v-if="g.settlementSequence && g.settlementSequence.length"
              class="history-settlement"
            >
              <div class="history-settlement-title">结算</div>
              <div
                v-for="s in g.settlementSequence"
                :key="s.step + s.boxId"
                class="history-settlement-item"
              >
                {{ s.boxId }}号箱: {{ money(s.amount) }}
              </div>
            </div>
          </div>
        </article>
      </section>

      <!-- 裁判出价弹窗 -->
      <div
        v-if="
          view === 'multiRoom' &&
          room &&
          room.phase === 'judge_offer' &&
          you &&
          you.isJudge
        "
        style="
          position: fixed;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          z-index: 99999;
          display: flex;
          align-items: center;
          justify-content: center;
          background: rgba(0, 0, 0, 0.7);
        "
      >
        <div
          style="
            background: #fffaf0;
            padding: 32px;
            border-radius: 12px;
            max-width: 520px;
            width: 90%;
            text-align: center;
            box-shadow: 0 30px 80px rgba(0, 0, 0, 0.5);
          "
        >
          <p
            style="
              margin: 0 0 8px;
              color: #65737c;
              font-size: 13px;
              font-weight: 800;
              text-transform: uppercase;
            "
          >
            裁判出价
          </p>
          <h2
            style="
              margin: 0 0 16px;
              color: #15202b;
              font-size: 20px;
              font-weight: 900;
            "
          >
            第{{ room.round }}轮，请给出报价
          </h2>
          <p
            v-if="room.smartOffer != null && !room.allSold"
            style="margin: 0 0 10px; color: #65737c; font-size: 13px"
          >
            智能裁判参考价：{{ money(room.smartOffer) }}
          </p>
          <p
            v-if="room.allSold"
            style="
              margin: 0 0 10px;
              color: #1d5d73;
              font-size: 13px;
              font-weight: 700;
            "
          >
            所有玩家均已出售，智能裁判自动出价
          </p>
          <input
            v-model.number="judgeOfferAmount"
            type="number"
            min="0"
            style="
              width: 100%;
              min-height: 60px;
              padding: 0 16px;
              border: 2px solid rgba(29, 39, 48, 0.2);
              border-radius: 8px;
              font-size: 28px;
              font-weight: 900;
              text-align: center;
              outline: none;
            "
            placeholder="输入报价金额"
            :disabled="room.allSold"
          />
          <button
            class="primary-button full"
            style="width: 100%; margin-top: 16px"
            type="button"
            :disabled="
              loading || judgeOfferAmount == null || judgeOfferAmount < 0
            "
            @click="submitJudgeOffer"
          >
            {{ room.allSold ? "确认" : "确认报价" }}
          </button>
        </div>
      </div>

      <div
        v-if="showModal"
        style="
          position: fixed;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          z-index: 99999;
          display: flex;
          align-items: center;
          justify-content: center;
          background: rgba(0, 0, 0, 0.7);
        "
      >
        <div
          style="
            background: #fffaf0;
            padding: 32px;
            border-radius: 12px;
            max-width: 520px;
            width: 90%;
            text-align: center;
            box-shadow: 0 30px 80px rgba(0, 0, 0, 0.5);
          "
        >
          <p
            style="
              margin: 0 0 8px;
              color: #65737c;
              font-size: 13px;
              font-weight: 800;
              text-transform: uppercase;
            "
          >
            裁判报价
          </p>
          <h2
            style="
              margin: 0 0 16px;
              color: #15202b;
              font-size: 20px;
              font-weight: 900;
            "
          >
            {{ offerModalTitle }}
          </h2>
          <div
            style="
              display: flex;
              align-items: center;
              justify-content: center;
              gap: 12px;
              min-height: 80px;
              margin: 16px 0;
              padding: 12px;
              border-radius: 8px;
              background: #15202b;
              color: #f0c36a;
              font-size: 40px;
              font-weight: 900;
            "
          >
            <span>{{
              activeOfferAmount == null ? "-" : money(activeOfferAmount)
            }}</span>
          </div>
          <!-- 玩家选择状态 -->
          <div
            v-if="view === 'multiRoom' && offerPlayerStatus.length"
            style="
              margin: 0 0 16px;
              padding: 10px;
              border-radius: 8px;
              background: rgba(29, 39, 48, 0.04);
              text-align: left;
            "
          >
            <p
              style="
                margin: 0 0 6px;
                color: #65737c;
                font-size: 12px;
                font-weight: 800;
              "
            >
              玩家选择进度
            </p>
            <div
              v-for="ps in offerPlayerStatus"
              :key="ps.code"
              style="
                display: flex;
                align-items: center;
                gap: 8px;
                padding: 4px 0;
                font-size: 13px;
              "
            >
              <span
                style="
                  display: inline-block;
                  width: 8px;
                  height: 8px;
                  border-radius: 50%;
                  flex-shrink: 0;
                "
                :style="{
                  background: ps.decided
                    ? ps.sold
                      ? '#bf3f37'
                      : '#1d5d73'
                    : '#d0cabc',
                }"
              ></span>
              <span
                :style="{
                  fontWeight: ps.isYou ? '800' : '400',
                  color: ps.isYou ? '#bf3f37' : '#2c3843',
                }"
                >{{ ps.label }}</span
              >
            </div>
          </div>
          <p style="margin: 0 0 20px; color: #5a6670; font-size: 14px">
            {{ offerModalNote }}
          </p>
          <div style="display: grid; grid-template-columns: 1fr 1fr; gap: 10px">
            <button
              style="
                display: inline-flex;
                align-items: center;
                justify-content: center;
                min-height: 44px;
                padding: 0 20px;
                border: 0;
                border-radius: 7px;
                background: #bf3f37;
                color: #fff;
                font-weight: 700;
                font-size: 15px;
              "
              type="button"
              :disabled="
                loading ||
                (view === 'singleGame' &&
                  singleGame &&
                  singleGame.acceptedOnce) ||
                (view === 'multiRoom' && you && (you.sold || you.isJudge))
              "
              @click="acceptActiveOffer"
            >
              {{
                (view === "singleGame" &&
                  singleGame &&
                  singleGame.acceptedOnce) ||
                (view === "multiRoom" && you && you.sold)
                  ? "已出售"
                  : "同意出售"
              }}
            </button>
            <button
              style="
                display: inline-flex;
                align-items: center;
                justify-content: center;
                min-height: 44px;
                padding: 0 20px;
                border: 1px solid rgba(29, 39, 48, 0.18);
                border-radius: 7px;
                background: transparent;
                color: #2c3843;
                font-weight: 700;
                font-size: 15px;
              "
              type="button"
              :disabled="
                loading ||
                (view === 'singleGame' &&
                  singleGame &&
                  singleGame.acceptedOnce) ||
                (view === 'multiRoom' && you && you.isJudge)
              "
              @click="rejectActiveOffer"
            >
              拒绝，进入下一轮
            </button>
          </div>
        </div>
      </div>

      <p v-if="message" class="toast" role="status">{{ message }}</p>

      <section
        v-if="showLargeScreen"
        class="large-screen-overlay"
        @click.self="showLargeScreen = false"
      >
        <header class="large-screen-header">
          <span class="large-screen-title">金额大屏</span>
          <span class="large-screen-subtitle"
            >{{
              activeAmounts.filter((item) => !item.opened).length
            }}个未公布</span
          >
          <button
            class="large-screen-close"
            type="button"
            @click="showLargeScreen = false"
          >
            关闭
          </button>
        </header>
        <div class="large-screen-grid">
          <span
            v-for="item in activeAmounts"
            :key="item.key"
            class="large-screen-chip"
            :class="{ dimmed: item.opened }"
            >{{ money(item.amount) }}</span
          >
        </div>
      </section>

      <!-- 多人模式揭示阶段弹窗 -->
      <div
        v-if="
          view === 'multiRoom' &&
          room &&
          room.phase === 'reveal' &&
          !revealDismissed
        "
        style="
          position: fixed;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          z-index: 99999;
          display: flex;
          align-items: center;
          justify-content: center;
          background: rgba(0, 0, 0, 0.7);
        "
      >
        <div
          style="
            background: #fffaf0;
            padding: 32px;
            border-radius: 12px;
            max-width: 480px;
            width: 90%;
            text-align: center;
            box-shadow: 0 30px 80px rgba(0, 0, 0, 0.5);
          "
        >
          <p
            style="
              margin: 0 0 8px;
              color: #65737c;
              font-size: 13px;
              font-weight: 800;
              text-transform: uppercase;
            "
          >
            揭示阶段
          </p>
          <h2
            style="
              margin: 0 0 16px;
              color: #15202b;
              font-size: 20px;
              font-weight: 900;
            "
          >
            打开你的筹码箱
          </h2>
          <p style="margin: 0 0 20px; color: #5a6670; font-size: 14px">
            点击你选择的{{ you && you.selectedBoxId }}号箱，查看箱内金额
          </p>
          <button
            class="primary-button full"
            style="width: 100%"
            type="button"
            @click="revealDismissed = true"
          >
            知道了
          </button>
        </div>
      </div>

      <!-- 多人模式排行榜弹窗 -->
      <div
        v-if="showLeaderboardModal && room && room.phase === 'finished'"
        style="
          position: fixed;
          top: 0;
          left: 0;
          right: 0;
          bottom: 0;
          z-index: 99999;
          display: flex;
          align-items: center;
          justify-content: center;
          background: rgba(0, 0, 0, 0.7);
        "
        @click.self="showLeaderboardModal = false"
      >
        <div
          style="
            background: #fffaf0;
            padding: 32px;
            border-radius: 12px;
            max-width: 600px;
            width: 90%;
            max-height: 80vh;
            overflow-y: auto;
            box-shadow: 0 30px 80px rgba(0, 0, 0, 0.5);
          "
        >
          <h2
            style="
              margin: 0 0 20px;
              color: #15202b;
              font-size: 22px;
              font-weight: 900;
              text-align: center;
            "
          >
            🏆 最终排行榜
          </h2>
          <div style="display: grid; gap: 10px">
            <div
              v-for="(player, index) in sortedLeaderboard"
              :key="player.code"
              style="display:grid;grid-template-columns:40px 1fr auto;align-items:center;gap:10px;padding:12px;border-radius:8px;background:player.isYou ? '#fff4ec' : '#fffdf7';border:1px solid rgba(29,39,48,0.1);"
            >
              <div
                style="
                  display: grid;
                  place-items: center;
                  width: 34px;
                  height: 34px;
                  border-radius: 50%;
                  background: #1d5d73;
                  color: #fff;
                  font-weight: 900;
                  font-size: 15px;
                "
              >
                {{ index + 1 }}
              </div>
              <div>
                <div style="font-weight: 800; color: #1d5d73">
                  {{ player.code }}
                </div>
                <div style="font-size: 13px; color: #5c6871">
                  {{ player.nickname }}
                </div>
              </div>
              <div style="font-weight: 900; font-size: 16px; color: #bf3f37">
                {{ money(player.balance) }}
              </div>
              <div
                style="
                  grid-column: 1/-1;
                  font-size: 12px;
                  color: #8c877d;
                  padding-top: 6px;
                  border-top: 1px solid rgba(29, 39, 48, 0.06);
                "
              >
                选择：{{ player.selectedBoxId || "-" }}号箱
                <span v-if="player.settlementAmount != null">
                  · 箱内：{{ money(player.settlementAmount) }}</span
                >
                <span v-if="player.sold"> · 已出售</span>
              </div>
              <div
                v-if="player.openedHistory && player.openedHistory.length"
                style="grid-column: 1/-1; font-size: 12px; color: #8c877d"
              >
                开箱记录：{{ openedHistoryText(player) }}
              </div>
            </div>
          </div>
          <button
            class="primary-button full"
            style="margin-top: 20px; width: 100%"
            type="button"
            @click="showLeaderboardModal = false"
          >
            关闭
          </button>
        </div>
      </div>
    </main>
  </div>
</template>

<script>
import coinIcon from "./assets/coin.svg";
import chestIcon from "./assets/chest.svg";

const AmountBoard = {
  name: "AmountBoard",
  props: {
    amounts: { type: Array, required: true },
    large: { type: Boolean, default: false },
  },
  data() {
    return { coinIcon };
  },
  methods: {
    money,
    openedHistoryText(player) {
      if (!player.openedHistory || !player.openedHistory.length) return "-";
      return player.openedHistory
        .map((h) => {
          if (typeof h === "object")
            return h.boxId + "(" + this.money(h.amount) + ")";
          return h;
        })
        .join(" → ");
    },
  },
  template: `
    <section class="info-panel amount-panel" :class="{ 'large-screen': large }">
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
  `,
};

const JudgePanel = {
  name: "JudgePanel",
  props: {
    phase: { type: String, required: true },
    rounds: { type: Array, required: true },
    currentOffer: { type: Number, default: null },
    disabled: { type: Boolean, default: false },
    decisionNote: { type: String, default: "" },
    hideActions: { type: Boolean, default: false },
  },
  emits: ["accept", "reject"],
  methods: {
    money,

    openedText(round) {
      if (!round || !round.opened || !round.opened.length) return "暂无开箱";
      return round.opened
        .map((item) => `${item.boxId}号${money(item.amount)}`)
        .join(" / ");
    },
  },
  template: `
    <section class="info-panel judge-panel">
      <div class="panel-title">
        <span>裁判报价</span>
        <strong>{{ currentOffer == null ? '-' : money(currentOffer) }}</strong>
      </div>
      <div class="offer-actions" v-if="phase === 'offer' && !hideActions">
        <button class="primary-button" type="button" :disabled="disabled" @click="$emit('accept')">出售</button>
        <button class="ghost-button" type="button" :disabled="disabled" @click="$emit('reject')">不出售</button>
      </div>
      <p v-if="decisionNote" class="note">{{ decisionNote }}</p>
      <div class="round-list">
        <article v-for="round in rounds" :key="round.round" class="round-card">
          <div class="round-header"><strong>第{{ round.round }}轮</strong><span>{{ round.offer != null ? '已报价' : (round.offers && round.offers.length ? '已报价' : '等待报价') }}</span></div>
          <div v-if="round.opened && round.opened.length" class="round-opened-grid">
            <div v-for="item in round.opened" :key="item.boxId" class="round-opened-item">
            <span>{{ item.boxId }}号</span>
            <div>{{ money(item.amount) }}</div>
            </div>
          </div>
          <p v-else>暂无开箱</p>
          <div v-if="round.offer != null" class="round-offer-highlight">{{ money(round.offer) }}</div>
          <div v-else-if="round.offers && round.offers.length" class="round-offer-highlight">{{ money(round.offers[0].amount) }}</div>
        </article>
      </div>
    </section>
  `,
};

const PlayerPanel = {
  name: "PlayerPanel",
  props: { players: { type: Array, required: true } },
  methods: {
    money,
    openedHistoryText(player) {
      if (!player.openedHistory || !player.openedHistory.length) return "-";
      return player.openedHistory
        .map((h) => {
          if (typeof h === "object")
            return h.boxId + "(" + this.money(h.amount) + ")";
          return h;
        })
        .join(" → ");
    },
  },
  template: `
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
            <em v-if="player.isJudge" style="color:#bf3f37;font-weight:800;">⚖️裁判</em>
          </div>
          <div class="player-meta">
            <span>密码箱：{{ player.selectedBoxId ? player.selectedBoxId + '号' : player.hasPendingChoice ? '判定中' : player.isJudge ? '裁判' : '未选择' }}</span>
            <span>金额：{{ money(player.balance) }}</span>
            <span>状态：{{ player.status === 'sold' ? '已出售' : '游戏中' }}</span>
            <span>历史：{{ player.openedHistory.length ? openedHistoryText(player) : '-' }}</span>
          </div>
        </article>
      </div>
    </section>
  `,
};

const RoomLog = {
  name: "RoomLog",
  props: { logs: { type: Array, required: true } },
  template: `
    <section class="info-panel log-panel">
      <div class="panel-title">
        <span>房间记录</span>
        <strong>{{ logs.length }}</strong>
      </div>
      <div class="log-list">
        <p v-for="(log, index) in logs.slice().reverse()" :key="index">{{ log }}</p>
      </div>
    </section>
  `,
};

const HistoryPanel = {
  name: "HistoryPanel",
  props: {
    game: { type: Object, required: true },
    multi: { type: Boolean, default: false },
  },
  methods: {
    money,
    formatSeconds(seconds) {
      const min = Math.floor(seconds / 60);
      const sec = seconds % 60;
      return `${min}分${sec}秒`;
    },
  },
  computed: {
    openedSettlementItems() {
      if (!this.game.boxes || !this.game.settlementSequence) return [];
      return this.game.settlementSequence.filter((s) => {
        const box = this.game.boxes.find((b) => b.id === s.boxId);
        return box && box.opened;
      });
    },
    playerSummary() {
      if (!this.multi) {
        // eslint-disable-next-line no-unexpected-multiline
        return [
          `密码箱：${this.game.selectedBoxId}号，`,
          `实际到手：${money(this.game.receivedAmount || 0)}`,
          `箱内金额：${money(this.game.selectedAmount || 0)}`,
        ];
      }
      return this.game.players.map((player) => {
        const mark = player.isYou ? "（自己）" : "";
        return `${player.code}${mark} ${player.nickname}：${
          player.selectedBoxId || "-"
        }号，实际到手${money(player.receivedAmount || 0)}`;
      });
    },
  },
  template: `
    <section class="info-panel history-panel">
      <div class="panel-title">
        <span>结算记录</span>
        <strong>{{ formatSeconds(game.playedSeconds || 0) }}</strong>
      </div>
      <div class="summary-list">
        <p v-for="item in playerSummary" :key="item">{{ item }}</p>
      </div>
      <div class="settlement-list">
        <p v-for="item in openedSettlementItems" :key="item.step + '-' + item.boxId + '-' + (item.player || '')">{{ item.player || item.opener || '玩家' }} 开启{{ item.boxId }}号箱，金额{{ money(item.amount) }}</p>
      </div>
    </section>
  `,
};

const LeaderBoard = {
  name: "LeaderBoard",
  props: { players: { type: Array, required: true } },
  methods: {
    money,
    openedSummary(player) {
      if (!player.openedHistory || !player.openedHistory.length) return "-";
      return player.openedHistory
        .map((h) => {
          if (typeof h === "object")
            return h.boxId + "(" + this.money(h.amount) + ")";
          return h;
        })
        .join(" → ");
    },
  },
  computed: {
    sortedPlayers() {
      return [...this.players].sort(
        (a, b) => (b.balance || 0) - (a.balance || 0),
      );
    },
  },
  template: `
    <section class="info-panel leaderboard-panel">
      <div class="panel-title">
        <span>排行榜</span>
        <strong>{{ players.filter(p => p.status === 'sold' || p.status === 'active').length }}</strong>
      </div>
      <div class="leaderboard-list">
        <article v-for="player in sortedPlayers" :key="player.code" class="leaderboard-row" :class="{ you: player.isYou }">
          <div class="leaderboard-rank">{{ player.seat }}</div>
          <div class="leaderboard-info">
            <span class="leaderboard-code">{{ player.code }}<span v-if="player.isJudge" style="color:#bf3f37;margin-left:4px;">⚖️裁判</span></span>
            <span class="leaderboard-nickname">{{ player.nickname }}</span>
          </div>
          <div class="leaderboard-amount">{{ money(player.balance) }}</div>
          <div class="leaderboard-history">{{ openedSummary(player) }}</div>
        </article>
      </div>
    </section>
  `,
};

function money(value) {
  if (value == null || Number.isNaN(Number(value))) return "-";
  const normalized = String(Math.trunc(Number(value)));
  const sign = normalized.startsWith("-") ? "-" : "";
  const digits = sign ? normalized.slice(1) : normalized;
  const groups = [];
  for (let index = digits.length; index > 0; index -= 4) {
    groups.unshift(digits.slice(Math.max(0, index - 4), index));
  }
  return `${sign}${groups.join(",")} 元`;
}

export default {
  components: {
    AmountBoard,
    JudgePanel,
    PlayerPanel,
    RoomLog,
    HistoryPanel,
    LeaderBoard,
  },
  data() {
    return {
      view: "home",
      singleGame: null,
      room: null,
      token: localStorage.getItem("moneyGameToken") || "",
      loading: false,
      message: "",
      showLargeScreen: false,
      showModal: false,
      showReveal: false,
      showLeaderboardModal: false,
      revealDismissed: false,
      history: [],
      historyLoaded: false,
      selectedHistoryId: null,
      poller: null,
      multiForm: {
        nickname: localStorage.getItem("moneyGameNickname") || "",
        code: "",
        people: 2,
        first: 3,
      },
      joinForm: {
        nickname: localStorage.getItem("moneyGameNickname") || "",
        code: "",
      },
      peopleOptions: [2, 3, 4, 5, 6, 7, 8],
      firstOptions: [1, 2, 3, 4, 5, 6, 7, 8],
      coinIcon,
      chestIcon,
      judgeOfferAmount: null,
    };
  },
  computed: {
    showLargeScreenBtn() {
      return (
        (this.view === "singleGame" && this.singleGame) ||
        (this.view === "multiRoom" && this.room)
      );
    },
    activeAmounts() {
      if (this.view === "singleGame" && this.singleGame)
        return this.singleGame.amountBoard;
      if (this.view === "multiRoom" && this.room) return this.room.amountBoard;
      return [];
    },
    modeTitle() {
      if (this.view === "singleGame") return "单人模式";
      if (this.view === "multiRoom") return "多人房间";
      if (this.view === "multiLobby") return "多人模式";
      return "";
    },
    you() {
      if (!this.room) return null;
      return this.room.players.find((player) => player.isYou) || null;
    },
    currentTurnText() {
      if (!this.room) return "-";
      if (this.room.phase === "lobby") return "等待玩家";
      if (this.room.phase === "choose_box") return "选择密码箱";
      if (this.room.phase === "reveal") return "打开筹码箱";
      if (this.room.currentTurn)
        return `${this.room.currentTurn.code}${
          this.room.currentTurn.isYou ? "（你）" : ""
        }`;
      if (this.room.phase === "offer") return "裁判报价";
      if (this.room.phase === "finished") return "已结算";
      return "-";
    },
    canDecideMulti() {
      if (
        !this.room ||
        this.room.phase !== "offer" ||
        !this.you ||
        this.you.hasDecided ||
        this.you.isJudge
      )
        return false;
      return true;
    },
    multiDecisionNote() {
      if (!this.room || this.room.phase !== "offer" || !this.you) return "";
      if (this.you.status === "sold")
        return "你已出售，只能拒绝报价，继续开箱。";
      if (this.you.hasDecided) return "你已完成本轮选择，等待其他玩家。";
      return "";
    },
    showOfferModal() {
      if (this.view === "singleGame" && this.singleGame)
        return this.singleGame.phase === "offer";
      if (this.view === "multiRoom" && this.room)
        return this.room.phase === "offer";
      return false;
    },
    activeOfferAmount() {
      if (this.view === "singleGame" && this.singleGame)
        return this.singleGame.currentOffer;
      if (this.view === "multiRoom" && this.you) return this.you.currentOffer;
      return null;
    },
    offerModalTitle() {
      if (this.view === "singleGame" && this.singleGame)
        return `第${this.singleGame.round}轮报价`;
      if (this.view === "multiRoom" && this.room)
        return `第${this.room.round}轮给你的报价`;
      return "裁判报价";
    },
    offerModalNote() {
      if (this.view === "singleGame")
        return "同意后立即进入结算；拒绝后进入下一轮开箱。";
      if (!this.you) return "等待房间同步。";
      if (this.you.status === "sold")
        return "你已出售，只能拒绝报价，继续开箱。";
      const progress = this.room.offerStatus
        ? `已选择 ${this.room.offerStatus.decided}/${this.room.offerStatus.total}。`
        : "";
      if (this.you.hasDecided)
        return `你已完成本轮选择，等待其他玩家。${progress}`;
      return `同意后你的金额变为报价，拒绝后继续下一轮；所有玩家选择后游戏推进。${progress}`;
    },
    offerModalActionable() {
      if (this.view === "singleGame") return true;
      return this.canDecideMulti;
    },
    sortedLeaderboard() {
      if (!this.room || !this.room.players) return [];
      const players = this.room.players.map((p) => {
        const box = this.room.boxes
          ? this.room.boxes.find((b) => b.id === p.selectedBoxId)
          : null;
        return {
          ...p,
          settlementAmount: box && box.opened ? box.amount : null,
          sold: p.status === "sold",
        };
      });
      return players.sort((a, b) => (b.balance || 0) - (a.balance || 0));
    },
    offerPlayerStatus() {
      if (!this.room || this.room.phase !== "offer" || !this.room.currentRound)
        return [];
      return this.room.players
        .filter((p) => p.selectedBoxId && !p.isJudge)
        .map((p) => {
          const decided = p.hasDecided;
          const sold = p.status === "sold";
          let label = `${p.code} ${p.nickname}`;
          if (decided && sold) label += " 已出售";
          else if (decided) label += " 已拒绝";
          else label += " 待选择";
          return { code: p.code, decided, sold, label, isYou: p.isYou };
        });
    },
  },
  watch: {
    "singleGame.phase"(val) {
      console.log("DEBUG phase =>", val);
      this.loading = false;
      this.showModal = val === "offer" && !this.singleGame?.acceptedOnce;
      this.showReveal = val === "reveal";
    },
    "singleGame.currentOffer"(val) {
      console.log("DEBUG offer =>", val);
    },
    "room.phase"(val) {
      console.log("DEBUG room.phase =>", val);
      this.showModal =
        val === "offer" &&
        !(this.you && this.you.isJudge) &&
        !(this.you && this.you.status === "sold");
      if (val === "judge_offer" && this.room && this.room.smartOffer != null) {
        this.judgeOfferAmount = this.room.smartOffer;
      }
      if (val === "reveal") this.revealDismissed = false;
      if (val === "finished") this.showLeaderboardModal = true;
    },
  },
  beforeUnmount() {
    this.stopPolling();
  },
  methods: {
    money,
    formatSeconds(seconds) {
      const min = Math.floor(seconds / 60);
      const sec = seconds % 60;
      return `${min}分${sec}秒`;
    },
    setMessage(text) {
      this.message = text;
      if (text) {
        clearTimeout(this.messageTimer);
        this.messageTimer = setTimeout(() => {
          this.message = "";
        }, 2600);
      }
    },
    async run(action, silent = false) {
      if (this.loading && !silent) return;
      this.loading = true;
      try {
        await action();
      } catch (error) {
        this.setMessage(error.message);
      } finally {
        this.loading = false;
      }
    },
    goHome() {
      this.stopPolling();
      this.view = "home";
      this.singleGame = null;
      this.room = null;
    },
    async showHistory() {
      this.stopPolling();
      if (!this.historyLoaded) {
        try {
          const data = await this.api("/history/", { method: "GET" });
          this.history = data.history || [];
          this.historyLoaded = true;
        } catch (e) {
          this.historyLoaded = true;
        }
      }
      this.selectedHistoryId = null;
      this.view = "history";
    },
    phaseLabel(phase) {
      const labels = {
        lobby: "等待加入",
        choose_box: "选择密码箱",
        open_boxes: "开箱轮次",
        offer: "裁判报价",
        reveal: "揭示阶段",
        finished: "结算完成",
      };
      return labels[phase] || phase;
    },
    boxClass(box) {
      return {
        opened: box.opened,
        selected: Boolean(box.selectedBy),
        hidden: box.amount == null,
      };
    },
    canClickSingleBox(box) {
      if (this.loading || !this.singleGame) return false;
      if (this.singleGame.phase === "choose_box") return true;
      if (this.singleGame.phase === "open_boxes")
        return !box.opened && !box.selectedBy;
      if (this.singleGame.phase === "reveal")
        return box.id === this.singleGame.selectedBoxId && !box.opened;
      if (this.singleGame.phase === "finished") return false;
      return false;
    },
    handleSingleBox(box) {
      if (this.singleGame.phase === "choose_box") {
        this.selectSingleBox(box.id);
        return;
      }
      if (this.singleGame.phase === "open_boxes") {
        this.openSingleBox(box.id);
        return;
      }
      if (this.singleGame.phase === "reveal") {
        this.revealSingleBox(box.id);
        return;
      }
      if (this.singleGame.phase === "finished") {
        this.openSingleBox(box.id);
        return;
      }
    },
    async startSingle() {
      this.stopPolling();
      await this.run(async () => {
        const data = await this.api("/single/start/", { method: "POST" });
        this.singleGame = data.game;
        this.view = "singleGame";
      });
    },
    async selectSingleBox(boxId) {
      await this.run(async () => {
        const data = await this.api(
          "/single/" + this.singleGame.id + "/select/",
          { method: "POST", body: { boxId } },
        );
        this.singleGame = data.game;
      });
    },
    async openSingleBox(boxId) {
      await this.run(async () => {
        const data = await this.api(
          "/single/" + this.singleGame.id + "/open/",
          { method: "POST", body: { boxId } },
        );
        this.singleGame = data.game;
      });
    },
    async decideSingle(accept) {
      await this.run(async () => {
        const data = await this.api(
          "/single/" + this.singleGame.id + "/decision/",
          { method: "POST", body: { accept } },
        );
        this.singleGame = data.game;
      });
    },
    async api(path, options = {}) {
      const response = await fetch("/api" + path, {
        method: options.method || "GET",
        headers: { "Content-Type": "application/json" },
        body: options.body ? JSON.stringify(options.body) : undefined,
      });
      const raw = await response.text();
      let data = null;
      try {
        data = raw ? JSON.parse(raw) : {};
      } catch (error) {
        throw new Error("接口返回格式错误");
      }
      if (!data.ok) throw new Error(data.error || "操作失败");
      return data;
    },
    rememberPlayer(nickname, token) {
      localStorage.setItem("moneyGameNickname", nickname);
      localStorage.setItem("moneyGameToken", token);
      this.token = token;
      this.multiForm.nickname = nickname;
      this.joinForm.nickname = nickname;
    },
    async createRoom() {
      await this.run(async () => {
        const data = await this.api("/rooms/create/", {
          method: "POST",
          body: {
            nickname: this.multiForm.nickname,
            code: this.multiForm.code,
            people: this.multiForm.people,
            first: this.multiForm.first,
          },
        });
        this.room = data.room;
        this.rememberPlayer(this.multiForm.nickname, data.token);
        this.view = "multiRoom";
        this.startPolling();
      });
    },
    async joinRoom() {
      await this.run(async () => {
        const data = await this.api("/rooms/join/", {
          method: "POST",
          body: { nickname: this.joinForm.nickname, code: this.joinForm.code },
        });
        this.room = data.room;
        this.rememberPlayer(this.joinForm.nickname, data.token);
        this.view = "multiRoom";
        this.startPolling();
      });
    },
    startPolling() {
      this.stopPolling();
      this.poller = setInterval(() => {
        this.refreshRoom(true);
      }, 1500);
    },
    stopPolling() {
      if (this.poller) {
        clearInterval(this.poller);
        this.poller = null;
      }
    },
    async refreshRoom(silent = false) {
      if (!this.room || !this.token) return;
      await this.run(async () => {
        const data = await this.api(
          "/rooms/" +
            this.room.code +
            "/?token=" +
            encodeURIComponent(this.token),
        );
        const prevPhase = this.room.phase;
        this.room = data.room;
        if (this.room.phase === "finished" && prevPhase !== "finished") {
          this.showLeaderboardModal = true;
        }
      }, silent);
    },
    canClickMultiBox(box) {
      if (this.loading || !this.room || !this.you) return false;
      if (this.room.phase === "choose_box")
        return (
          !this.you.selectedBoxId &&
          !this.you.hasPendingChoice &&
          !box.selectedBy &&
          !this.you.isJudge
        );
      if (this.room.phase === "open_boxes")
        return Boolean(
          this.room.currentTurn &&
            this.room.currentTurn.isYou &&
            !box.opened &&
            !box.selectedBy,
        );
      if (this.room.phase === "reveal")
        return box.id === this.you.selectedBoxId && !box.opened;
      return false;
    },
    canBecomeJudge() {
      if (this.loading || !this.room || !this.you) return false;
      if (this.room.phase !== "choose_box") return false;
      if (
        this.you.selectedBoxId ||
        this.you.isJudge ||
        this.you.hasPendingChoice
      )
        return false;
      // 已有裁判时不能再选
      return !this.room.players.some((p) => p.isJudge);
    },
    handleMultiBox(box) {
      if (this.room.phase === "choose_box") {
        this.chooseMultiBox(box.id);
        return;
      }
      if (this.room.phase === "open_boxes") {
        this.openMultiBox(box.id);
        return;
      }
      if (this.room.phase === "reveal") {
        this.openMultiBox(box.id);
        return;
      }
    },
    async chooseJudge() {
      await this.run(async () => {
        const data = await this.api("/rooms/" + this.room.code + "/select/", {
          method: "POST",
          body: { token: this.token, boxId: "__judge__" },
        });
        this.room = data.room;
      });
    },
    async chooseMultiBox(boxId) {
      await this.run(async () => {
        const data = await this.api("/rooms/" + this.room.code + "/select/", {
          method: "POST",
          body: { token: this.token, boxId },
        });
        this.room = data.room;
      });
    },
    async openMultiBox(boxId) {
      await this.run(async () => {
        const data = await this.api("/rooms/" + this.room.code + "/open/", {
          method: "POST",
          body: { token: this.token, boxId },
        });
        this.room = data.room;
      });
    },
    async decideMulti(accept) {
      await this.run(async () => {
        const data = await this.api("/rooms/" + this.room.code + "/decision/", {
          method: "POST",
          body: { token: this.token, accept },
        });
        this.room = data.room;
        if (this.room.phase === "finished") this.stopPolling();
      });
    },
    restartGame() {
      if (this.view === "singleGame") {
        this.restartSingle();
        return;
      }
    },
    async revealSingleBox(boxId) {
      await this.run(async () => {
        const data = await this.api(
          "/single/" + this.singleGame.id + "/reveal/",
          { method: "POST", body: { boxId } },
        );
        this.singleGame = data.game;
      });
    },
    async restartSingle() {
      this.stopPolling();
      await this.run(async () => {
        const data = await this.api("/single/start/", { method: "POST" });
        this.singleGame = data.game;
      });
    },
    async resetRoom() {
      if (!this.room || !this.token) return;
      await this.run(async () => {
        const data = await this.api("/rooms/" + this.room.code + "/reset/", {
          method: "POST",
          body: { token: this.token },
        });
        this.room = data.room;
        this.showLeaderboardModal = false;
        this.startPolling();
      });
    },
    async openNextRound() {
      if (!this.room || !this.token) return;
      await this.run(async () => {
        const data = await this.api(
          "/rooms/" + this.room.code + "/open-next-round/",
          { method: "POST", body: { token: this.token } },
        );
        this.room = data.room;
        if (this.room.phase === "choose_box") {
          this.showLeaderboardModal = false;
        }
      });
    },
    async joinNextRound() {
      if (!this.room || !this.token) return;
      await this.run(async () => {
        const data = await this.api(
          "/rooms/" + this.room.code + "/join-next-round/",
          { method: "POST", body: { token: this.token } },
        );
        this.room = data.room;
        if (this.room.phase === "choose_box") {
          this.showLeaderboardModal = false;
        }
      });
    },
    openedHistoryText(player) {
      if (!player.openedHistory || !player.openedHistory.length) return "";
      return player.openedHistory
        .map((h) => {
          if (typeof h === "object")
            return h.boxId + "(" + this.money(h.amount) + ")";
          return h;
        })
        .join(" → ");
    },
    async submitJudgeOffer() {
      if (this.judgeOfferAmount == null || this.judgeOfferAmount < 0) return;
      await this.run(async () => {
        const data = await this.api(
          "/rooms/" + this.room.code + "/judge-offer/",
          {
            method: "POST",
            body: { token: this.token, amount: this.judgeOfferAmount },
          },
        );
        this.room = data.room;
        this.judgeOfferAmount = null;
      });
    },
    acceptActiveOffer() {
      this.showModal = false;
      if (this.view === "singleGame") {
        this.decideSingle(true);
        return;
      }
      if (this.view === "multiRoom") this.decideMulti(true);
    },
    rejectActiveOffer() {
      if (this.view === "singleGame") {
        this.decideSingle(false);
        return;
      }
      if (this.view === "multiRoom") this.decideMulti(false);
    },
  },
};
</script>

<style>
* {
  box-sizing: border-box;
}
body {
  margin: 0;
  background: #f4f1e8;
  color: #1d2730;
}
button,
input,
select {
  font: inherit;
}
button {
  cursor: pointer;
}
button:disabled {
  cursor: not-allowed;
  opacity: 0.55;
}
#app {
  min-height: 100vh;
  font-family: Inter, "Microsoft YaHei", "PingFang SC", Arial, sans-serif;
  background: linear-gradient(135deg, rgba(37, 87, 115, 0.14), transparent 34%),
    linear-gradient(315deg, rgba(191, 63, 55, 0.12), transparent 36%), #f4f1e8;
}
.app-shell {
  width: min(1480px, calc(100vw - 32px));
  margin: 0 auto;
  padding: 18px 0 32px;
}
.topbar {
  display: flex;
  align-items: center;
  justify-content: space-between;
  min-height: 58px;
  gap: 16px;
}
.brand {
  display: inline-flex;
  align-items: center;
  gap: 10px;
  border: 0;
  background: transparent;
  color: #15202b;
  font-weight: 800;
  font-size: 20px;
}
.brand-mark {
  display: grid;
  place-items: center;
  width: 38px;
  height: 38px;
  border-radius: 8px;
  background: #1d5d73;
  color: #fff8e3;
  box-shadow: 0 10px 22px rgba(29, 93, 115, 0.22);
}
.topbar-meta {
  display: flex;
  align-items: center;
  gap: 12px;
  color: #5e6972;
}
.home-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 18px;
  min-height: calc(100vh - 108px);
}
.mode-panel {
  position: relative;
  display: flex;
  flex-direction: column;
  justify-content: space-between;
  min-height: 560px;
  overflow: hidden;
  padding: clamp(28px, 5vw, 56px);
  border: 1px solid rgba(28, 39, 48, 0.12);
  border-radius: 8px;
  color: #fff;
  isolation: isolate;
}
.mode-panel::before {
  content: "";
  position: absolute;
  inset: 0;
  z-index: -1;
  background: linear-gradient(
    180deg,
    rgba(8, 18, 27, 0.32),
    rgba(8, 18, 27, 0.82)
  );
}
.setup-panel,
.info-panel {
  border: 1px solid rgba(29, 39, 48, 0.12);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.84);
  box-shadow: 0 18px 44px rgba(32, 39, 43, 0.08);
  padding: 16px;
}
.info-panel .panel-title {
  margin-bottom: 12px;
}
.info-panel .amount-grid {
  gap: 8px;
}
.info-panel .player-list {
  display: grid;
  gap: 10px;
}
.info-panel .round-list {
  display: grid;
  gap: 10px;
}
.info-panel .log-list {
  display: grid;
  gap: 6px;
}
.form-grid {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 14px;
  margin: 20px 0;
}
label {
  display: grid;
  gap: 8px;
  color: #51606a;
  font-size: 14px;
  font-weight: 700;
}
input,
select {
  width: 100%;
  min-height: 44px;
  padding: 0 12px;
  border: 1px solid rgba(29, 39, 48, 0.17);
  border-radius: 6px;
  background: #fff;
  color: #1d2730;
  outline: none;
}
.game-layout {
  display: grid;
  grid-template-columns: minmax(0, 1fr) minmax(360px, 430px);
  gap: 18px;
  align-items: start;
}
.status-strip {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 10px;
}
.status-strip > div:first-child {
  grid-column: 1 / 3;
}
.status-strip > div {
  padding: 14px;
  border: 1px solid rgba(29, 39, 48, 0.12);
  border-radius: 8px;
  background: rgba(255, 255, 255, 0.82);
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.04);
}
.label {
  display: block;
  margin-bottom: 5px;
  color: #65737c;
  font-size: 12px;
  font-weight: 800;
}
.box-grid {
  margin-top: 20px;
  display: grid;
  grid-template-columns: repeat(6, 1fr);
  justify-content: center;
  gap: 10px;
}
.box-tile {
  position: relative;
  display: grid;
  place-items: center;
  gap: 8px;
  min-width: 118px;
  height: 118px;
  padding: 12px;
  border: 1px solid rgba(20, 32, 43, 0.16);
  border-radius: 8px;
  background: linear-gradient(
      160deg,
      rgba(255, 255, 255, 0.14),
      rgba(255, 255, 255, 0)
    ),
    #f0b84f;
  color: #2d210c;
  box-shadow: inset 0 -10px 20px rgba(82, 55, 8, 0.12);
  transition: transform 0.15s ease;
}

.box-owner {
  position: absolute;
  top: 2px;
  left: 6px;
  font-size: 14px;
}

.box-tile:not(:disabled):hover {
  transform: translateY(-3px);
  box-shadow: 0 14px 24px rgba(75, 61, 38, 0.16),
    inset 0 -10px 20px rgba(82, 55, 8, 0.12);
}
.box-tile.opened {
  background: #d9d5c7;
  color: #596068;
  box-shadow: none;
}
.box-number {
  position: relative;
  display: grid;
  place-items: center;
  width: 64px;
  height: 54px;
}
.box-number strong {
  position: absolute;
  left: 50%;
  top: 54%;
  z-index: 1;
  min-width: 28px;
  padding: 1px 5px;
  border-radius: 999px;
  background: rgba(24, 20, 14, 0.82);
  color: #f6d35b;
  transform: translate(-50%, -50%);
}
.chest-icon {
  width: 64px;
  height: 54px;
  object-fit: contain;
  filter: drop-shadow(0 6px 8px rgba(89, 48, 12, 0.28));
}
.box-amount {
  font-size: 15px;
  font-weight: 900;
  color: #7b4f06;
}
.side-stack {
  display: grid;
  gap: 14px;
}
.panel-title {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  margin-bottom: 14px;
}
.amount-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 6px;
}
.amount-chip {
  display: inline-flex;
  align-items: center;
  gap: 6px;
  min-height: 34px;
  padding: 0 10px;
  border-radius: 6px;
  background: #163746;
  color: #f0c36a;
  font-size: 13px;
  font-weight: 900;
  white-space: nowrap;
}
.coin-icon {
  flex: 0 0 auto;
  width: 18px;
  height: 18px;
  object-fit: contain;
}
.amount-chip.dimmed {
  background: #d8d2c4;
  color: #8c877d;
  text-decoration: line-through;
}
.primary-button,
.ghost-button,
.secondary-button {
  display: inline-flex;
  align-items: center;
  justify-content: center;
  gap: 6px;
  min-height: 44px;
  padding: 0 20px;
  border: 0;
  border-radius: 7px;
  font-weight: 700;
  font-size: 15px;
  cursor: pointer;
}
.primary-button {
  background: #bf3f37;
  color: #fff;
  box-shadow: 0 8px 16px rgba(191, 63, 55, 0.22);
}
.primary-button:disabled {
  opacity: 0.55;
  cursor: not-allowed;
}
.ghost-button {
  border: 1px solid rgba(29, 39, 48, 0.18);
  background: transparent;
  color: #2c3843;
}
.ghost-button:hover {
  background: rgba(29, 39, 48, 0.04);
}
.secondary-button {
  background: #1d5d73;
  color: #fff;
  box-shadow: 0 8px 16px rgba(29, 93, 115, 0.2);
}
.offer-actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
  margin-bottom: 12px;
}
.round-list,
.player-list,
.log-list {
  display: grid;
  gap: 8px;
  max-height: 320px;
  overflow: auto;
}
.round-card,
.player-row {
  padding: 10px;
  border: 1px solid rgba(29, 39, 48, 0.1);
  border-radius: 7px;
  background: #fffdf7;
}
.player-row.you {
  border-color: rgba(191, 63, 55, 0.35);
  background: #fff4ec;
}
.player-main {
  display: flex;
  align-items: center;
  gap: 8px;
}
.player-main strong {
  color: #1d5d73;
}
.player-meta {
  display: grid;
  grid-template-columns: repeat(2, minmax(0, 1fr));
  gap: 5px 10px;
  color: #5c6871;
  font-size: 12px;
}
.modal-backdrop {
  position: fixed;
  inset: 0;
  z-index: 20;
  display: grid;
  place-items: center;
  padding: 20px;
  background: rgba(14, 24, 32, 0.58);
}
.offer-modal {
  width: min(520px, 100%);
  padding: 26px;
  border-radius: 8px;
  background: #fffaf0;
  box-shadow: 0 26px 80px rgba(0, 0, 0, 0.28);
}
.offer-amount {
  display: flex;
  align-items: center;
  justify-content: center;
  gap: 12px;
  min-height: 96px;
  margin: 14px 0;
  border-radius: 8px;
  background: #15202b;
  color: #f0c36a;
  font-size: clamp(36px, 7vw, 58px);
  font-weight: 900;
}
.remaining-count {
}
.your-turn {
  animation: pulse 1.5s infinite;
}
@keyframes pulse {
  0%,
  100% {
    opacity: 1;
  }
  50% {
    opacity: 0.5;
  }
}

.amount-panel {
  margin-top: 15px;
}
.offer-note {
  margin: 0 0 18px;
  color: #5a6670;
}
.offer-modal-actions {
  display: grid;
  grid-template-columns: 1fr 1fr;
  gap: 10px;
}

.history-layout {
  max-width: 780px;
  margin: 0 auto;
}
.history-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  margin-bottom: 20px;
}
.history-header h2 {
  margin: 0;
  color: #1d2730;
  font-size: 22px;
}
.history-empty {
  padding: 40px;
  text-align: center;
  color: #8c877d;
  font-size: 15px;
}
.history-card {
  margin-bottom: 12px;
  padding: 16px;
  border: 1px solid rgba(29, 39, 48, 0.12);
  border-radius: 8px;
  background: #fff;
  cursor: pointer;
  transition: all 0.2s;
}
.history-card:hover {
  border-color: rgba(29, 93, 115, 0.25);
  box-shadow: 0 4px 16px rgba(0, 0, 0, 0.06);
}
.history-card-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.history-date {
  color: #65737c;
  font-size: 13px;
}
.history-duration {
  margin-left: 10px;
  color: #8c877d;
  font-size: 12px;
}
.history-result {
  padding: 4px 12px;
  border-radius: 6px;
  font-weight: 800;
  font-size: 14px;
}
.history-result.sold {
  background: rgba(191, 63, 55, 0.1);
  color: #bf3f37;
}
.history-result.not-sold {
  background: rgba(29, 93, 115, 0.1);
  color: #1d5d73;
}
.history-card-meta {
  display: flex;
  gap: 16px;
  margin-top: 6px;
  color: #5a6670;
  font-size: 13px;
}
.history-card-detail {
  margin-top: 14px;
  padding-top: 14px;
  border-top: 1px solid rgba(29, 39, 48, 0.1);
}
.history-rounds {
  display: grid;
  gap: 10px;
}
.history-round {
  padding: 10px;
  border: 1px solid rgba(29, 39, 48, 0.08);
  border-radius: 6px;
  background: #faf8f3;
}
.history-round-title {
  color: #1d5d73;
  font-weight: 800;
  font-size: 13px;
  margin-bottom: 6px;
}
.history-round-boxes {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 4px;
}
.history-box {
  padding: 2px 6px;
  border-radius: 4px;
  background: rgba(21, 32, 43, 0.04);
  color: #4a5863;
  font-size: 12px;
  font-weight: 600;
  text-align: center;
}
.history-round-offer {
  margin-top: 6px;
  padding: 6px;
  background: #15202b;
  color: #f0c36a;
  font-size: 13px;
  font-weight: 900;
  text-align: center;
  border-radius: 4px;
}
.history-settlement {
  margin-top: 10px;
  padding: 10px;
  border: 1px solid rgba(29, 39, 48, 0.08);
  border-radius: 6px;
  background: #f4f1e8;
}
.history-settlement-title {
  color: #65737c;
  font-size: 12px;
  font-weight: 800;
  margin-bottom: 4px;
}
.history-settlement-item {
  color: #4a5863;
  font-size: 13px;
  padding: 2px 0;
}
.offer-waiting {
  display: grid;
  place-items: center;
  min-height: 44px;
  border-radius: 7px;
  background: rgba(29, 93, 115, 0.12);
  color: #1d5d73;
  font-weight: 900;
}
.round-opened-grid {
  display: grid;
  grid-template-columns: repeat(3, 1fr);
  gap: 8px;
  margin-top: 6px;
}
.round-opened-item {
  padding: 3px 6px;
  border-radius: 4px;
  background: rgba(21, 32, 43, 0.04);
  color: #4a5863;
  font-size: 12px;
  font-weight: 600;
  text-align: center;
}
.round-offer-highlight {
  margin-top: 8px;
  padding: 10px;
  border-radius: 6px;
  background: linear-gradient(135deg, #15202b, #1d3240);
  color: #f0c36a;
  font-size: 16px;
  font-weight: 900;
  text-align: center;
  box-shadow: 0 4px 12px rgba(21, 32, 43, 0.25);
}
.round-offer-highlight::before {
  content: "裁判报价";
  display: block;
  font-size: 10px;
  font-weight: 800;
  color: #8c9ba8;
  text-transform: uppercase;
  margin-bottom: 2px;
  letter-spacing: 1px;
}
.round-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
}
.round-header strong {
  color: #1d5d73;
}
.round-card:hover {
  border-color: rgba(29, 93, 115, 0.25);
  box-shadow: 0 2px 12px rgba(0, 0, 0, 0.06);
  transition: all 0.2s ease;
}
.toast {
  position: fixed;
  left: 50%;
  bottom: 24px;
  z-index: 10;
  width: min(520px, calc(100vw - 32px));
  margin: 0;
  padding: 13px 16px;
  border-radius: 7px;
  background: #15202b;
  color: #fff;
  text-align: center;
  transform: translateX(-50%);
  box-shadow: 0 16px 34px rgba(21, 32, 43, 0.24);
}

.large-screen-overlay {
  position: fixed;
  inset: 0;
  z-index: 30;
  display: flex;
  flex-direction: column;
  padding: 32px;
  background: linear-gradient(
      180deg,
      rgba(8, 22, 32, 0.98),
      rgba(14, 38, 50, 0.99)
    ),
    #0a1a26;
  overflow-y: auto;
}
.large-screen-header {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 16px;
  margin-bottom: 28px;
}
.large-screen-title {
  color: #fff5d6;
  font-size: 26px;
  font-weight: 900;
}
.large-screen-subtitle {
  color: #f0c36a;
  font-size: 16px;
  font-weight: 700;
}
.large-screen-close {
  min-height: 38px;
  padding: 0 18px;
  border: 1px solid rgba(255, 255, 255, 0.2);
  border-radius: 7px;
  background: rgba(255, 255, 255, 0.1);
  color: #fff;
  cursor: pointer;
}
.large-screen-grid {
  display: grid;
  grid-template-columns: repeat(5, 1fr);
  gap: 10px;
}
.large-screen-chip {
  display: flex;
  align-items: center;
  justify-content: center;
  min-height: 56px;
  padding: 8px 12px;
  border: 1px solid rgba(240, 195, 106, 0.35);
  border-radius: 8px;
  background: rgba(240, 195, 106, 0.08);
  color: #f6d35b;
  font-size: 20px;
  font-weight: 900;
}
.large-screen-chip.dimmed {
  border-color: rgba(255, 255, 255, 0.06);
  background: rgba(80, 90, 96, 0.25);
  color: rgba(255, 255, 255, 0.3);
  box-shadow: none;
}

.leaderboard-panel {
  padding: 16px;
}
.leaderboard-list {
  display: grid;
  gap: 6px;
  max-height: 400px;
  overflow-y: auto;
}
.leaderboard-row {
  display: grid;
  grid-template-columns: 28px 1fr auto;
  align-items: center;
  gap: 8px;
  padding: 10px;
  border: 1px solid rgba(29, 39, 48, 0.08);
  border-radius: 7px;
  background: #fffdf7;
}
.leaderboard-row.you {
  border-color: rgba(191, 63, 55, 0.35);
  background: #fff4ec;
}
.leaderboard-rank {
  display: grid;
  place-items: center;
  width: 26px;
  height: 26px;
  border-radius: 50%;
  background: #1d5d73;
  color: #fff;
  font-size: 13px;
  font-weight: 900;
}
.leaderboard-row.you .leaderboard-rank {
  background: #bf3f37;
}
.leaderboard-info {
  display: flex;
  flex-direction: column;
  gap: 1px;
  min-width: 0;
}
.leaderboard-code {
  color: #1d5d73;
  font-weight: 800;
  font-size: 13px;
}
.leaderboard-nickname {
  color: #5c6871;
  font-size: 12px;
  overflow: hidden;
  text-overflow: ellipsis;
  white-space: nowrap;
}
.leaderboard-amount {
  color: #bf3f37;
  font-weight: 900;
  font-size: 14px;
  text-align: right;
  white-space: nowrap;
}
.leaderboard-history {
  grid-column: 1 / -1;
  color: #8c877d;
  font-size: 12px;
  margin-top: 2px;
  padding-top: 4px;
  border-top: 1px solid rgba(29, 39, 48, 0.06);
  word-break: break-all;
}

@media (max-width: 1080px) {
  .game-layout,
  .home-grid,
  .lobby-layout {
    grid-template-columns: 1fr;
  }
  .side-stack {
    grid-template-columns: repeat(2, minmax(0, 1fr));
  }
}
@media (max-width: 760px) {
  .box-grid {
    grid-template-columns: repeat(5, 1fr);
    gap: 10px;
  }
  .box-tile {
    min-width: 64px;
    height: 106px;
    padding: 6px;
  }
  .large-screen-chip {
    min-height: 48px;
    font-size: 16px;
  }
}
</style>
