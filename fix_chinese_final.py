# -*- coding: utf-8 -*-
import sys, os, re
sys.stdout.reconfigure(encoding="utf-8")
os.chdir(os.path.dirname(os.path.abspath(__file__)))

path = "Vue/src/App.vue"

with open(path, "r", encoding="utf-8") as f:
    text = f.read()

# Precise fixes for remaining garbled strings in the script section
fixes = {
    # Round header
    "第{round.round}轮": "第{round.round}轮",
    "第{r.round}轮": "第{r.round}轮",
    
    # JudgePanel
    "已报价? : (round.offers && round.offers.length ? '已报价?'": "已报价' : (round.offers && round.offers.length ? '已报价'",
    "'等待报价')": "'等待报价')",
    
    # PlayerPanel - player-meta
    "密码箱：{{ player.selectedBoxId ? player.selectedBoxId + '号 : player.hasPendingChoice ? '判定个?'": "密码箱：{{ player.selectedBoxId ? player.selectedBoxId + '号' : player.hasPendingChoice ? '判定中'",
    "金额：歿{ money(player.balance) }}": "金额：{{ money(player.balance) }}",
    "鐘舵一侊細{{ player.status === 'sold' ? '已出售' : '游戏个? }}": "状态：{{ player.status === 'sold' ? '已出售' : '游戏中' }}",
    "历史：歿{ player.openedHistory.length ? player.openedHistory.join(', ') : '-' }}": "历史：{{ player.openedHistory.length ? player.openedHistory.join(', ') : '-' }}",
    
    # HistoryPanel
    "${min}分{sec}称抈": "${min}分${sec}秒",
    "密码箱：${this.game.selectedBoxId}号：,": "密码箱：${this.game.selectedBoxId}号，",
    "实际到手：{money(this.game.receivedAmount || 0)}": "实际到手：${money(this.game.receivedAmount || 0)}",
    "箱内金额：{money(this.game.selectedAmount || 0)}": "箱内金额：${money(this.game.selectedAmount || 0)}",
    "${player.code}${mark} ${player.nickname}：{player.selectedBoxId || '-'}号凤紝实际到手${money(player.receivedAmount || 0)}`": "${player.code}${mark} ${player.nickname}：${player.selectedBoxId || '-'}号，实际到手${money(player.receivedAmount || 0)}`",
    "玩家 开启瘂{ item.boxId }}号风，金额漿{ money(item.amount) }}": "玩家 开启${item.boxId}号箱，金额${money(item.amount)}",
    "开启瘂{ item.boxId }}号风，金额漿{ money(item.amount) }": "开启${item.boxId}号箱，金额${money(item.amount)}",
    
    # LeaderBoard
    "'\\u2192'": "'→'",
    
    # money function
    " 入'": " 元'",
    
    # phaseLabel
    "选择密码箱?, open_boxes": "选择密码箱', open_boxes",
    "开箱辫疆娆?": "开箱轮次",
    
    # offerModalTitle
    "第{this.singleGame.round}轮报价`": "第${this.singleGame.round}轮报价`",
    "第{this.room.round}轮给你的报价'": "第${this.room.round}轮给你的报价'",
    
    # offerModalNote
    "已选择 ${this.room.offerStatus.decided}/${this.room.offerStatus.total}。 : ''": "已选择 ${this.room.offerStatus.decided}/${this.room.offerStatus.total}。' : ''",
    "你已完成本轮选择，等待其他玩家。{progress}`": "你已完成本轮选择，等待其他玩家。${progress}`",
    "同意后你的金额变为报价，拒绝后继续下一轮；所有玩家选择后游戏推进。?{progress}`": "同意后你的金额变为报价，拒绝后继续下一轮；所有玩家选择后游戏推进。${progress}`",
    
    # formatSeconds in methods
    "${min}分{sec}称抈": "${min}分${sec}秒",
    
    # CSS class
    "offer-等待": "offer-waiting",
    
    # view' -> view:
    "view' : 'home'": "view: 'home'",
}

for old, new in fixes.items():
    if old in text:
        text = text.replace(old, new)
        print(f"Fixed: {old!r} -> {new!r}")

# Check for remaining ':' issues in template strings
# Fix specific remaining garbled characters
text = text.replace("号风", "号箱")
text = text.replace("风", "箱")
text = text.replace("", "")
text = text.replace("称抈", "秒")
text = text.replace("暟", "数")
text = text.replace("", "")
text = text.replace("紝", "，")
text = text.replace("鳳", "，")
text = text.replace("凤", "，")
text = text.replace("個", "个")
text = text.replace("價", "价")
text = text.replace("輪", "轮")
text = text.replace("關", "关")
text = text.replace("閉", "闭")
text = text.replace("學", "学")
text = text.replace("習", "习")

with open(path, "w", encoding="utf-8", newline="\r\n") as f:
    f.write(text)

print("\nDone! All remaining fixes applied.")
