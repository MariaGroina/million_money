import random
import time
import uuid
from threading import RLock


SINGLE_GAMES = {}
ROOMS = {}
STATE_LOCK = RLock()

RPS_OPTIONS = ("rock", "paper", "scissors")
RPS_LABELS = {
    "rock": "石头",
    "paper": "布",
    "scissors": "剪刀",
}
RPS_WINNERS = {
    ("rock", "scissors"),
    ("scissors", "paper"),
    ("paper", "rock"),
}
AMOUNT_POOLS = (
    (0, 1, 5, 10, 50, 100, 200, 300, 400, 500, 600, 700, 800, 900),
    tuple(range(2000, 10000, 1000)),
    tuple(range(10000, 100000, 10000)),
    tuple(range(100000, 1000001, 100000)),
)


class GameError(Exception):
    pass


def now_seconds():
    return int(time.time())


def make_id():
    return uuid.uuid4().hex[:12]


def make_token():
    return uuid.uuid4().hex


def clamp_int(value, minimum, maximum, name):
    try:
        number = int(value)
    except (TypeError, ValueError):
        raise GameError(f"{name}必须是数字")
    if number < minimum or number > maximum:
        raise GameError(f"{name}必须在{minimum}-{maximum}之间")
    return number


def normalize_room_code(code=None):
    if code is None or str(code).strip() == "":
        for _ in range(1000):
            generated = f"{random.randint(0, 9999):04d}"
            if generated not in ROOMS:
                return generated
        raise GameError("暂时无法生成新的房间号")
    normalized = str(code).strip()
    if not normalized.isdigit() or len(normalized) != 4:
        raise GameError("房间号必须是四位数字")
    return normalized


def generate_amounts(total):
    group_sizes = [total // 4] * 4
    for index in random.sample(range(4), total % 4):
        group_sizes[index] += 1

    amounts = []
    for size, pool in zip(group_sizes, AMOUNT_POOLS):
        if size <= len(pool):
            amounts.extend(random.sample(pool, size))
        else:
            amounts.extend(random.choices(pool, k=size))
    random.shuffle(amounts)
    return amounts


def make_boxes(total):
    amounts = generate_amounts(total)
    return [
        {
            "id": index + 1,
            "amount": amount,
            "opened": False,
        }
        for index, amount in enumerate(amounts)
    ]


def get_box(container, box_id):
    try:
        normalized = int(box_id)
    except (TypeError, ValueError):
        raise GameError("箱子编号无效")
    for box in container["boxes"]:
        if box["id"] == normalized:
            return box
    raise GameError("箱子不存在")


def rounded_offer(value):
    if value <= 0:
        return 0
    if value < 1000:
        return int(round(value / 10) * 10)
    if value < 10000:
        return int(round(value / 100) * 100)
    return int(round(value / 1000) * 1000)


def calculate_offer(amounts, round_number, total_boxes):
    if not amounts:
        return 0
    average = sum(amounts) / len(amounts)
    factor = min(0.80, 0.25 + (round_number - 1) * 0.12)
    return max(10, rounded_offer(average * factor))


def amount_board(boxes):
    opened_counts = {}
    for box in boxes:
        if box["opened"]:
            opened_counts[box["amount"]] = opened_counts.get(box["amount"], 0) + 1

    board = []
    seen_counts = {}
    for amount in sorted(box["amount"] for box in boxes):
        seen_counts[amount] = seen_counts.get(amount, 0) + 1
        board.append(
            {
                "amount": amount,
                "opened": seen_counts[amount] <= opened_counts.get(amount, 0),
            }
        )
    return [
        {
            **item,
            "key": f"{item['amount']}-{index}",
        }
        for index, item in enumerate(board)
    ]


def openable_single_boxes(game):
    selected = game.get("selected_box_id")
    return [
        box
        for box in game["boxes"]
        if not box["opened"] and box["id"] != selected
    ]


def single_visible_boxes(game):
    reveal_all = game["phase"] == "finished"
    selected = game.get("selected_box_id")
    boxes = []
    for box in game["boxes"]:
        boxes.append(
            {
                "id": box["id"],
                "opened": box["opened"] or reveal_all,
                "selectedBy": "玩家" if box["id"] == selected else None,
                "amount": box["amount"] if box["opened"] or reveal_all or (game["phase"] == "reveal" and box["id"] == game["selected_box_id"]) else None,
            }
        )
    return boxes


def make_single_round(game):
    quota = max(1, 7 - game["round_number"])
    target = min(quota, len(openable_single_boxes(game)))
    game["current_round"] = {
        "round": game["round_number"],
        "quota": quota,
        "target": target,
        "opened": [],
        "offer": None,
    }
    game["rounds"].append(game["current_round"])
    game["phase"] = "open_boxes" if target else "offer"


def reveal_single_box(game_id, box_id):
    game = require_single(game_id)
    if game["phase"] != "reveal":
        raise GameError("当前不能开箱")
    box = get_box(game, box_id)
    if box["id"] != game["selected_box_id"]:
        raise GameError("只能打开自己选择的箱子")
    if box["opened"]:
        raise GameError("这个箱子已经打开")
    box["opened"] = True
    if not game.get("sold"):
        game["received_amount"] = box["amount"]
    finish_single(game, sold=game.get("sold", False))
    return game


def finish_single(game, sold):
    selected_box = get_box(game, game["selected_box_id"])
    settlement_sequence = []

    for box in openable_single_boxes(game):
        step = {"step": "open_remaining", "boxId": box["id"], "amount": box["amount"]}
        settlement_sequence.append(step)

    selected_box["opened"] = True
    settlement_sequence.append(
        {
            "step": "open_player_box",
            "boxId": selected_box["id"],
            "amount": selected_box["amount"],
        }
    )

    game["phase"] = "finished"
    game["ended_at"] = now_seconds()
    game["sold"] = sold
    game["received_amount"] = (
        game["current_offer"] if sold else selected_box["amount"]
    )
    game["settlement_sequence"] = settlement_sequence


def create_single_game():
    game_id = make_id()
    game = {
        "id": game_id,
        "mode": "single",
        "boxes": make_boxes(25),
        "phase": "choose_box",
        "selected_box_id": None,
        "round_number": 0,
        "current_round": None,
        "current_offer": None,
        "rounds": [],
        "opened_sequence": [],
        "started_at": now_seconds(),
        "ended_at": None,
        "sold": False,
        "received_amount": None,
        "settlement_sequence": [],
    }
    SINGLE_GAMES[game_id] = game
    return game


def select_single_box(game_id, box_id):
    game = require_single(game_id)
    if game["phase"] != "choose_box":
        raise GameError("当前不能选择筹码箱")
    box = get_box(game, box_id)
    game["selected_box_id"] = box["id"]
    game["round_number"] = 1
    make_single_round(game)
    return game


def open_single_box(game_id, box_id):
    game = require_single(game_id)
    if game["phase"] not in ("open_boxes", "finished"):
        raise GameError("当前不能开箱")
    box = get_box(game, box_id)
    if box["opened"]:
        raise GameError("这个箱子已经打开")
    if box["id"] == game["selected_box_id"]:
        raise GameError("不能打开自己的筹码箱")

    box["opened"] = True
    item = {
        "boxId": box["id"],
        "amount": box["amount"],
    }
    game["opened_sequence"].append(item)

    if game["phase"] == "finished":
        return game

    game["current_round"]["opened"].append(item)

    if (
        len(game["current_round"]["opened"]) >= game["current_round"]["target"]
        or not openable_single_boxes(game)
    ):
        remaining = [
            box["amount"]
            for box in game["boxes"]
            if not box["opened"]
        ]
        offer = calculate_offer(remaining, game["round_number"], 25)
        game["current_offer"] = offer
        game["current_round"]["offer"] = offer
        game["phase"] = "offer"
    return game


def decide_single_offer(game_id, accept):
    game = require_single(game_id)
    if game["phase"] != "offer":
        raise GameError("当前没有裁判报价")
    if accept:
        if game.get("sold") or game.get("accepted_once"):
            raise GameError("你的箱子已出售，无法再次出售")
        game["received_amount"] = game["current_offer"]
        game["sold"] = True
        game["accepted_once"] = True

    if openable_single_boxes(game):
        game["round_number"] += 1
        game["current_offer"] = None
        make_single_round(game)
    else:
        if game.get("accepted_once"):
            game["phase"] = "reveal"
            game["current_offer"] = None
        else:
            finish_single(game, sold=False)
    return game


def require_single(game_id):
    game = SINGLE_GAMES.get(game_id)
    if not game:
        raise GameError("游戏不存在或已重启")
    return game


def serialize_single(game):
    selected_amount = None
    if game["phase"] == "finished" and game["selected_box_id"]:
        selected_amount = get_box(game, game["selected_box_id"])["amount"]

    return {
        "id": game["id"],
        "mode": "single",
        "phase": game["phase"],
        "selectedBoxId": game["selected_box_id"],
        "selectedAmount": selected_amount,
        "round": game["round_number"],
        "currentRound": game["current_round"],
        "currentOffer": game["current_offer"],
        "boxes": single_visible_boxes(game),
        "amountBoard": amount_board(game["boxes"]),
        "rounds": game["rounds"],
        "openedSequence": game["opened_sequence"],
        "acceptedOnce": game.get("accepted_once", False),
        "sold": game["sold"],
        "receivedAmount": game["received_amount"],
        "startedAt": game["started_at"],
        "endedAt": game["ended_at"],
        "playedSeconds": (
            (game["ended_at"] or now_seconds()) - game["started_at"]
        ),
        "settlementSequence": game["settlement_sequence"],
        "boxAmounts": [
            {
                "boxId": box["id"],
                "amount": box["amount"],
            }
            for box in game["boxes"]
        ]
        if game["phase"] == "finished"
        else [],
    }


def create_player(nickname, seat):
    name = str(nickname or "").strip()
    if not name:
        raise GameError("昵称不能为空")
    if len(name) > 16:
        raise GameError("昵称最多16个字符")
    return {
        "token": make_token(),
        "seat": seat,
        "code": f"{seat}P",
        "nickname": name,
        "selected_box_id": None,
        "balance": 0,
        "status": "active",
        "opened_history": [],
        "received_amount": None,
        "sold_round": None,
        "sold_order": None,
        "is_judge": False,
    }


STALE_ROOM_SECONDS = 1800
STALE_LOBBY_SECONDS = 300

def cleanup_stale_rooms():
    now = now_seconds()
    stale = []
    for code, room in list(ROOMS.items()):
        timeout = STALE_LOBBY_SECONDS if room["phase"] == "lobby" else STALE_ROOM_SECONDS
        if now - room["last_active_at"] > timeout:
            stale.append(code)
    for code in stale:
        del ROOMS[code]

def touch_room(room):
    room["last_active_at"] = now_seconds()


def create_room(nickname, people, first, code=None):
    people_count = clamp_int(people, 2, 8, "参与人数")
    first_count = clamp_int(first, 1, 8, "第一轮开箱数")
    cleanup_stale_rooms()
    room_code = normalize_room_code(code)
    if room_code in ROOMS:
        raise GameError("房间号已存在")

    total_boxes = people_count * (first_count * (first_count + 1) // 2 + 1)
    player = create_player(nickname, 1)
    room = {
        "created_at": now_seconds(),
        "last_active_at": now_seconds(),
        "code": room_code,
        "people": people_count,
        "first": first_count,
        "total_boxes": total_boxes,
        "boxes": make_boxes(total_boxes),
        "players": [player],
        "phase": "lobby",
        "pending_choices": {},
        "round_number": 0,
        "current_round": None,
        "rounds": [],
        "logs": [
            f"房间{room_code}已创建，等待{people_count}名玩家加入。"
        ],
        "started_at": now_seconds(),
        "ended_at": None,
        "settlement_sequence": [],
        "sold_counter": 0,
    }
    ROOMS[room_code] = room
    return room, player


def join_room(code, nickname):
    room = require_room(code)
    touch_room(room)
    if room["phase"] != "lobby":
        raise GameError("游戏已经开始，不能加入")
    if len(room["players"]) >= room["people"]:
        raise GameError("房间人数已满")
    if any(player["nickname"] == nickname for player in room["players"]):
        raise GameError("房间内已有相同昵称")

    player = create_player(nickname, len(room["players"]) + 1)
    room["players"].append(player)
    room["logs"].append(f"{player['code']} {player['nickname']} 加入房间。")
    if len(room["players"]) == room["people"]:
        room["phase"] = "choose_box"
        room["logs"].append("人数已满，进入选箱轮次。")
    return room, player


def require_room(code):
    room = ROOMS.get(str(code).strip())
    if not room:
        raise GameError("房间不存在")
    return room


def require_player(room, token):
    for player in room["players"]:
        if player["token"] == token:
            return player
    raise GameError("玩家身份无效")


def selected_box_owner(room, box_id):
    for player in room["players"]:
        if player["selected_box_id"] == box_id:
            return player
    return None


def active_players(room):
    return [
        player
        for player in room["players"]
        if player["status"] == "active"
    ]


def free_openable_boxes(room):
    selected = {
        player["selected_box_id"]
        for player in room["players"]
        if player["selected_box_id"]
    }
    return [
        box
        for box in room["boxes"]
        if not box["opened"] and box["id"] not in selected
    ]


def rps_winner(left, right):
    rounds = []
    while True:
        left_throw = random.choice(RPS_OPTIONS)
        right_throw = random.choice(RPS_OPTIONS)
        rounds.append(
            {
                "left": left["code"],
                "leftThrow": RPS_LABELS[left_throw],
                "right": right["code"],
                "rightThrow": RPS_LABELS[right_throw],
            }
        )
        if left_throw == right_throw:
            continue
        if (left_throw, right_throw) in RPS_WINNERS:
            return left, right, rounds
        return right, left, rounds


def resolve_conflict(players):
    ordered = sorted(players, key=lambda item: item["seat"])
    winner = ordered[0]
    losers = []
    rounds = []
    for challenger in ordered[1:]:
        winner, loser, duel_rounds = rps_winner(winner, challenger)
        losers.append(loser)
        rounds.extend(duel_rounds)
    return winner, losers, rounds


def maybe_resolve_multiplayer_choices(room):
    waiting = [
        player
        for player in room["players"]
        if player["selected_box_id"] is None
    ]
    if not waiting:
        start_multi_round(room)
        return
    if any(player["token"] not in room["pending_choices"] for player in waiting):
        return

    grouped = {}
    judge_contenders = []
    for player in waiting:
        choice = room["pending_choices"][player["token"]]
        if choice == "__judge__":
            judge_contenders.append(player)
        else:
            grouped.setdefault(choice, []).append(player)

    room["pending_choices"] = {}

    # 处理裁判争夺
    if judge_contenders:
        if len(judge_contenders) == 1:
            judge_contenders[0]["is_judge"] = True
            room["logs"].append(f"{judge_contenders[0]['code']} 成为本局裁判。")
        else:
            winner, losers, rounds = resolve_conflict(judge_contenders)
            winner["is_judge"] = True
            loser_codes = "、".join(p["code"] for p in losers)
            room["logs"].append(
                f"裁判发生争夺，{winner['code']}胜出成为裁判，{loser_codes}需要重新选择。"
            )
            for item in rounds:
                room["logs"].append(
                    f"{item['left']}出{item['leftThrow']}，"
                    f"{item['right']}出{item['rightThrow']}。"
                )
            # 裁判失败的玩家需要重选，但不再做裁判
            for player in losers:
                room["logs"].append(f"{player['code']} 请重新选择箱子或裁判。")

    # 处理箱子选择
    for box_id, contenders in grouped.items():
        if selected_box_owner(room, box_id):
            for player in contenders:
                room["logs"].append(
                    f"{player['code']} 选择的{box_id}号箱已被锁定，需要重选。"
                )
            continue
        if len(contenders) == 1:
            player = contenders[0]
            player["selected_box_id"] = box_id
            room["logs"].append(f"{player['code']} 锁定{box_id}号筹码箱。")
            continue

        winner, losers, rounds = resolve_conflict(contenders)
        winner["selected_box_id"] = box_id
        loser_codes = "、".join(player["code"] for player in losers)
        room["logs"].append(
            f"{box_id}号箱发生争夺，{winner['code']}胜出，{loser_codes}需要重选。"
        )
        for item in rounds:
            room["logs"].append(
                f"{item['left']}出{item['leftThrow']}，"
                f"{item['right']}出{item['rightThrow']}。"
            )

    # 检查是否已有裁判和至少一个非裁判玩家选好箱子
    judge_exists = any(p["is_judge"] for p in room["players"])
    all_non_judge_ready = all(
        p["selected_box_id"] or p["is_judge"]
        for p in room["players"]
    )
    import sys
    print(f"[DEBUG] maybe_resolve: judge_exists={judge_exists}, all_non_judge_ready={all_non_judge_ready}, players={[(p['code'], p['selected_box_id'], p.get('is_judge')) for p in room['players']]}", file=sys.stderr)
    if judge_exists and all_non_judge_ready:
        start_multi_round(room)
    elif not judge_exists and all(p["selected_box_id"] for p in room["players"]):
        # 无人做裁判，正常开始
        start_multi_round(room)


def choose_multi_box(code, token, box_id):
    import sys
    print(f"[DEBUG] choose_multi_box: box_id={repr(box_id)}, type={type(box_id).__name__}", file=sys.stderr)
    room = require_room(code)
    touch_room(room)
    player = require_player(room, token)
    if room["phase"] != "choose_box":
        raise GameError("当前不能选择筹码箱")
    if player["selected_box_id"]:
        raise GameError("你已经锁定筹码箱")
    if player["is_judge"]:
        raise GameError("你已经是裁判")
    # 选择裁判：box_id 为 "__judge__" 时选择做裁判
    if box_id == "__judge__":
        # 不能同时有多个裁判
        if any(p["is_judge"] for p in room["players"]):
            raise GameError("本局已有一名裁判")
        room["pending_choices"][player["token"]] = "__judge__"
        room["logs"].append(f"{player['code']} 提交了裁判选择。")
        maybe_resolve_multiplayer_choices(room)
        return room
    box = get_box(room, box_id)
    owner = selected_box_owner(room, box["id"])
    if owner:
        raise GameError(f"{box['id']}号箱已经被{owner['code']}选中")
    room["pending_choices"][player["token"]] = box["id"]
    room["logs"].append(f"{player['code']} 提交了筹码箱选择。")
    maybe_resolve_multiplayer_choices(room)
    return room


def start_multi_round(room):
    room["round_number"] += 1
    quota = max(1, room["first"] - room["round_number"] + 1)
    import sys
    print(f"[DEBUG] start_multi_round: round={room['round_number']}, quota={quota}, unopened={sum(1 for b in room['boxes'] if not b['opened'])}", file=sys.stderr)
    # 所有玩家（包括裁判和已出售的）都参与开箱
    all_players = [p for p in room["players"] if p["selected_box_id"] or p.get("is_judge")]
    mini_orders = []
    for _ in range(quota):
        seats = [player["seat"] for player in all_players]
        random.shuffle(seats)
        mini_orders.append(seats)

    round_record = {
        "round": room["round_number"],
        "quota": quota,
        "miniOrders": mini_orders,
        "miniIndex": 0,
        "turnIndex": 0,
        "opened": [],
        "offers": [],
        "decisions": {},
    }
    room["current_round"] = round_record
    room["rounds"].append(round_record)
    room["phase"] = "open_boxes"
    sold_count = sum(1 for p in room["players"] if p["status"] == "sold")
    judge_name = next((p["code"] for p in room["players"] if p.get("is_judge")), None)
    if judge_name:
        room["logs"].append(
            f"第{room['round_number']}轮开始，裁判{judge_name}参与开箱，每位玩家开{quota}个箱子。"
        )
    else:
        room["logs"].append(
            f"第{room['round_number']}轮开始，每位玩家开{quota}个箱子。"
        )


def current_turn_player(room):
    if room["phase"] != "open_boxes" or not room["current_round"]:
        return None
    round_record = room["current_round"]
    mini_orders = round_record["miniOrders"]
    if round_record["miniIndex"] >= len(mini_orders):
        return None
    order = mini_orders[round_record["miniIndex"]]
    if round_record["turnIndex"] >= len(order):
        return None
    seat = order[round_record["turnIndex"]]
    for player in room["players"]:
        if player["seat"] == seat:
            return player
    return None


def make_multi_offer(room):
    judge = next((p for p in room["players"] if p["is_judge"]), None)
    if judge:
        # 计算智能报价供裁判参考
        unopened_amounts = [
            box["amount"]
            for box in room["boxes"]
            if not box["opened"]
        ]
        smart_offer = calculate_offer(
            unopened_amounts,
            room["round_number"],
            room["total_boxes"],
        )
        # 检查是否所有有箱子的玩家都已出售
        all_sold = all(
            p["status"] == "sold" or p.get("is_judge")
            for p in room["players"]
            if p["selected_box_id"]
        )
        room["phase"] = "judge_offer"
        room["current_round"]["offers"] = []
        room["current_round"]["judge_offer"] = None
        room["current_round"]["judge_token"] = judge["token"]
        room["current_round"]["smart_offer"] = smart_offer
        room["current_round"]["all_sold"] = all_sold
        if all_sold:
            room["current_round"]["judge_offer"] = smart_offer
            room["current_round"]["judge_price"] = smart_offer
            eligible = [p for p in room["players"] if p["selected_box_id"]]
            offers = [
                {"player": p["code"], "seat": p["seat"], "amount": smart_offer}
                for p in eligible
            ]
            room["current_round"]["offers"] = offers
            room["phase"] = "offer"
            room["logs"].append(f"所有玩家已出售，智能裁判自动出价{smart_offer}。")
        else:
            room["logs"].append(f"轮到裁判{judge['code']}出价（智能参考：{smart_offer}）。")
        return
    # 无裁判时自动报价
    unopened_amounts = [
        box["amount"]
        for box in room["boxes"]
        if not box["opened"]
    ]
    offer = calculate_offer(
        unopened_amounts,
        room["round_number"],
        room["total_boxes"],
    )
    eligible = [p for p in room["players"] if p["selected_box_id"]]
    offers = [
        {
            "player": player["code"],
            "seat": player["seat"],
            "amount": offer,
        }
        for player in eligible
    ]
    room["current_round"]["offers"] = offers
    room["phase"] = "offer"
    room["logs"].append(f"第{room['round_number']}轮统一报价{offer}。")


def advance_multi_turn(room):
    remaining = free_openable_boxes(room)
    import sys
    print(f"[DEBUG] advance_multi_turn: miniIndex={room['current_round']['miniIndex']}, turnIndex={room['current_round']['turnIndex']}, free_boxes={len(remaining)}", file=sys.stderr)
    if not remaining:
        make_multi_offer(room)
        return

    round_record = room["current_round"]
    order = round_record["miniOrders"][round_record["miniIndex"]]
    if round_record["turnIndex"] + 1 < len(order):
        round_record["turnIndex"] += 1
        return

    if round_record["miniIndex"] + 1 < len(round_record["miniOrders"]):
        round_record["miniIndex"] += 1
        round_record["turnIndex"] = 0
        return

    make_multi_offer(room)


def open_multi_box(code, token, box_id):
    room = require_room(code)
    touch_room(room)
    player = require_player(room, token)
    if room["phase"] == "reveal":
        # reveal阶段依次开箱，检查是否轮到该玩家
        if "reveal_order" not in room:
            room["reveal_order"] = sorted(
                [p for p in room["players"] if p["selected_box_id"]],
                key=lambda x: x["seat"],
            )
            room["reveal_index"] = 0
        if room["reveal_index"] >= len(room["reveal_order"]):
            raise GameError("所有玩家已打开筹码箱")
        current_reveal = room["reveal_order"][room["reveal_index"]]
        if current_reveal["token"] != player["token"]:
            raise GameError(f"当前轮到{current_reveal['code']}打开筹码箱")
        result = reveal_multi_player_box(room, player, box_id)
        room["reveal_index"] += 1
        return result
    if room["phase"] == "finished":
        return room
    if room["phase"] != "open_boxes":
        raise GameError("当前不能开箱")
    current_player = current_turn_player(room)
    if not current_player or current_player["token"] != player["token"]:
        raise GameError("还没有轮到你开箱")
    box = get_box(room, box_id)
    if box["opened"]:
        raise GameError("这个箱子已经打开")
    if selected_box_owner(room, box["id"]):
        raise GameError("不能打开玩家持有的筹码箱")

    box["opened"] = True
    item = {
        "boxId": box["id"],
        "amount": box["amount"],
        "player": player["code"],
        "round": room["round_number"],
        "miniRound": room["current_round"]["miniIndex"] + 1,
    }
    player["opened_history"].append({"boxId": box["id"], "amount": box["amount"]})
    room["current_round"]["opened"].append(item)
    room["logs"].append(
        f"{player['code']} 打开{box['id']}号箱，金额{box['amount']}。"
    )
    advance_multi_turn(room)
    return room


def reveal_multi_player_box(room, player, box_id):
    import sys
    if not player["selected_box_id"]:
        raise GameError("你没有选择的筹码箱")
    if box_id != player["selected_box_id"]:
        raise GameError("只能打开自己选择的筹码箱")
    box = get_box(room, box_id)
    if box["opened"]:
        raise GameError("这个箱子已经打开")

    box["opened"] = True
    # 检查是否有裁判购买了此玩家的箱子
    trade_found = None
    if "pending_trades" in room:
        for trade in room["pending_trades"]:
            if trade["seller_token"] == player["token"] and trade["seller_box_id"] == box_id:
                trade_found = trade
                break
    print(f"[DEBUG] reveal_multi: player={player['code']}, box={box_id}, amount={box['amount']}, trade_found={trade_found is not None}, player_status={player['status']}", file=sys.stderr)
    if trade_found:
        # 箱子内金额归裁判所有
        judge = next((p for p in room["players"] if p["token"] == trade_found["judge_token"]), None)
        if judge:
            old_balance = judge["balance"]
            judge["balance"] += box["amount"]
            judge["received_amount"] = (judge["received_amount"] or 0) + box["amount"]
            print(f"[DEBUG] reveal_multi: judge {judge['code']} balance {old_balance} -> {judge['balance']}", file=sys.stderr)
            room["logs"].append(f"裁判{judge['code']}获得{player['code']}的{box_id}号箱内{box['amount']}。")
        # 卖家已出售，不再获得箱内金额
        room["logs"].append(f"{player['code']} 的{box_id}号箱已被裁判购买，箱内金额{box['amount']}归裁判所有。")
    elif player["status"] == "active":
        old_balance = player["balance"]
        player["balance"] += box["amount"]
        player["received_amount"] = (player["received_amount"] or 0) + box["amount"]
        print(f"[DEBUG] reveal_multi: player {player['code']} balance {old_balance} -> {player['balance']}", file=sys.stderr)
        room["logs"].append(f"{player['code']} 打开了自己的筹码箱，金额{box['amount']}。")
    else:
        room["logs"].append(f"{player['code']} 打开了自己的筹码箱，金额{box['amount']}（已出售）。")

    # 记录reveal完成
    if "revealed" not in room:
        room["revealed"] = []
    room["revealed"].append(player["token"])

    # 检查是否所有玩家都已reveal
    all_revealed = all(
        p["selected_box_id"] is None or p["token"] in room["revealed"]
        for p in room["players"]
    )
    if all_revealed:
        finish_room(room)
    else:
        # 通知下一个玩家开箱
        next_player = None
        for p in sorted(room["players"], key=lambda x: x["seat"]):
            if p["selected_box_id"] and p["token"] not in room["revealed"]:
                next_player = p
                break
        if next_player:
            room["logs"].append(f"轮到{next_player['code']}打开自己的筹码箱。")
    return room


def current_offer_for_player(room, player):
    if not room["current_round"]:
        return None
    for offer in room["current_round"].get("offers", []):
        if offer["seat"] == player["seat"]:
            return offer["amount"]
    return None


def reset_room(code, token):
    room = require_room(code)
    # 查找房主（seat=1）
    host = None
    for p in room["players"]:
        if p["seat"] == 1:
            host = p
            break
    if not host:
        raise GameError("房间数据异常，未找到房主")
    if host["token"] != token:
        raise GameError("只有房主可以重置房间")
    player = host
    total_boxes = room["people"] * (room["first"] * (room["first"] + 1) // 2 + 1)
    # 保存当前余额
    previous_balances = {p["token"]: p["balance"] for p in room["players"]}
    import sys
    print(f"[DEBUG] reset_room: previous_balances={[(p['code'], p['balance']) for p in room['players']]}", file=sys.stderr)
    room["boxes"] = make_boxes(total_boxes)
    room["phase"] = "choose_box"
    room["pending_choices"] = {}
    room["round_number"] = 0
    room["current_round"] = None
    room["rounds"] = []
    room["logs"] = [f"房主{player['nickname']}开启了下一局，余额保留。"]
    room["sold_counter"] = 0
    room["revealed"] = []
    if "pending_trades" in room:
        del room["pending_trades"]
    if "reveal_order" in room:
        del room["reveal_order"]
    if "reveal_index" in room:
        del room["reveal_index"]
    room["next_round_ready"] = False
    room["next_round_players"] = set()
    for p in room["players"]:
        p["status"] = "active"
        p["selected_box_id"] = None
        p["received_amount"] = None
        p["current_offer"] = None
        p["hasDecided"] = False
        p["is_judge"] = False
        # 保留余额，不清零
        p["balance"] = previous_balances.get(p["token"], 0)
        p["opened_history"] = []
        p["sold_round"] = None
        p["sold_order"] = None
        if "hasPendingChoice" in p:
            del p["hasPendingChoice"]
    return room


def open_next_round(code, token):
    """房主开启下一轮，房间进入 next_round 阶段等待其他玩家确认"""
    room = require_room(code)
    touch_room(room)
    if room["phase"] != "finished":
        raise GameError("当前对局尚未结束")
    host = next((p for p in room["players"] if p["seat"] == 1), None)
    if not host or host["token"] != token:
        raise GameError("只有房主可以开启下一轮")
    if room.get("next_round_ready", False):
        raise GameError("下一轮已开启")
    room["next_round_ready"] = True
    room["next_round_players"] = {host["token"]}
    room["logs"].append(f"房主{host['nickname']}开启了下一轮，其他玩家可点击\"进入下一轮\"。")
    return room


def join_next_round(code, token):
    """其他玩家加入下一轮"""
    room = require_room(code)
    touch_room(room)
    player = require_player(room, token)
    if room["phase"] != "finished":
        raise GameError("当前对局尚未结束")
    if not room.get("next_round_ready"):
        raise GameError("房主尚未开启下一轮")
    if "next_round_players" not in room:
        room["next_round_players"] = set()
    room["next_round_players"].add(player["token"])
    # 检查是否所有玩家都已确认
    all_confirmed = all(
        p["token"] in room["next_round_players"]
        for p in room["players"]
    )
    import sys
    print(f"[DEBUG] join_next_round: player={player['code']}, all_confirmed={all_confirmed}, next_round_players={list(room['next_round_players'])}", file=sys.stderr)
    if all_confirmed:
        # 所有人都确认了，直接重置房间
        host = next((p for p in room["players"] if p["seat"] == 1), None)
        host_token = host["token"] if host else token
        print(f"[DEBUG] join_next_round: calling reset_room with host_token, players={[(p['code'], p['balance']) for p in room['players']]}", file=sys.stderr)
        result = reset_room(code, host_token)
        print(f"[DEBUG] join_next_round: after reset_room, players={[(p['code'], p['balance']) for p in room['players']]}", file=sys.stderr)
        return result
    room["logs"].append(f"{player['code']} 确认进入下一轮。")
    return room


def submit_judge_offer(code, token, amount):
    """裁判提交报价"""
    room = require_room(code)
    touch_room(room)
    player = require_player(room, token)
    if room["phase"] != "judge_offer":
        raise GameError("当前不是裁判出价阶段")
    if not player["is_judge"]:
        raise GameError("只有裁判可以出价")
    if room["current_round"].get("judge_offer") is not None:
        raise GameError("裁判已经出价")
    try:
        offer_amount = int(amount)
    except (TypeError, ValueError):
        raise GameError("报价必须是数字")
    if offer_amount < 0:
        raise GameError("报价不能为负数")
    room["current_round"]["judge_offer"] = offer_amount
    # 记录裁判报价金额，等玩家接受时再扣钱
    room["current_round"]["judge_price"] = offer_amount
    # 给所有选了箱子的玩家报价
    eligible = [p for p in room["players"] if p["selected_box_id"]]
    offers = [
        {
            "player": p["code"],
            "seat": p["seat"],
            "amount": offer_amount,
        }
        for p in eligible
    ]
    room["current_round"]["offers"] = offers
    room["phase"] = "offer"
    room["logs"].append(f"裁判{player['code']}出价{offer_amount}，余额{player['balance']}。")
    return room


def decide_multi_offer(code, token, accept):
    room = require_room(code)
    touch_room(room)
    player = require_player(room, token)
    if room["phase"] != "offer":
        raise GameError("当前没有裁判报价")
    if accept and player["status"] == "sold":
        raise GameError("你已经出售过箱子，无法再次出售")
    if player["token"] in room["current_round"]["decisions"]:
        raise GameError("你已经做出选择")
    if player["is_judge"]:
        raise GameError("裁判不需要做选择")

    room["current_round"]["decisions"][player["token"]] = bool(accept)
    offer = current_offer_for_player(room, player)
    judge_price = room["current_round"].get("judge_price")
    if accept:
        room["sold_counter"] += 1
        player["status"] = "sold"
        # 有裁判时，从裁判余额扣除报价金额
        judge = next((p for p in room["players"] if p.get("is_judge")), None)
        if judge and judge_price is not None:
            judge["balance"] -= judge_price
            # 记录交易信息，结算时给裁判加回箱内金额
            if "pending_trades" not in room:
                room["pending_trades"] = []
            room["pending_trades"].append({
                "judge_token": judge["token"],
                "seller_token": player["token"],
                "seller_box_id": player["selected_box_id"],
                "price": offer,
                "round": room["round_number"],
            })
            room["logs"].append(f"裁判{judge['code']}以{judge_price}购买了{player['code']}的{player['selected_box_id']}号箱，余额{judge['balance']}。")
        player["balance"] += offer
        player["received_amount"] = (player["received_amount"] or 0) + offer
        player["sold_round"] = room["round_number"]
        player["sold_order"] = room["sold_counter"]
        room["logs"].append(f"{player['code']} 接受报价，获得{offer}。")
    else:
        room["logs"].append(f"{player['code']} 拒绝报价，继续游戏。")

    # 检查是否所有玩家都已做出决定
    all_offered_seats = {o["seat"] for o in room["current_round"]["offers"]}
    all_decided_seats = {
        require_player(room, t)["seat"]
        for t in room["current_round"]["decisions"]
    }
    import sys
    print(f"[DEBUG] decide_multi_offer: code={code}, accept={accept}, phase={room['phase']}, offered={all_offered_seats}, decided={all_decided_seats}, decisions={len(room['current_round']['decisions'])}", file=sys.stderr)
    if all_offered_seats.issubset(all_decided_seats):
        remaining = free_openable_boxes(room)
        total_unopened = sum(1 for b in room["boxes"] if not b["opened"])
        selected = {p["selected_box_id"] for p in room["players"] if p["selected_box_id"]}
        print(f"[DEBUG] remaining={len(remaining)}, total_unopened={total_unopened}, selected={selected}", file=sys.stderr)
        if remaining:
            room["logs"].append(f"还有{len(remaining)}个非玩家箱子未开，继续下一轮。")
            start_multi_round(room)
        else:
            # 非玩家箱子已全部开完 -> 进入reveal阶段
            room["phase"] = "reveal"
            room["current_round"] = None
            room["logs"].append("所有箱子已开完，请玩家依次打开自己的筹码箱。")
    return room


def finish_room(room):
    if room["phase"] == "finished":
        return

    room["phase"] = "finished"
    room["ended_at"] = now_seconds()

    last_sold_round = max(
        (player["sold_round"] or 0 for player in room["players"]),
        default=0,
    )
    last_sellers = [
        player
        for player in room["players"]
        if player["sold_round"] == last_sold_round and last_sold_round
    ]
    last_sellers = sorted(last_sellers, key=lambda item: item["seat"])
    opener = "裁判"
    if last_sellers:
        opener = "、".join(player["code"] for player in last_sellers)

    selected_ids = {
        player["selected_box_id"]
        for player in room["players"]
        if player["selected_box_id"]
    }
    for box in room["boxes"]:
        if not box["opened"] and box["id"] not in selected_ids:
            box["opened"] = True
            room["settlement_sequence"].append(
                {
                    "step": "open_remaining",
                    "opener": opener,
                    "boxId": box["id"],
                    "amount": box["amount"],
                }
            )

    for player in sorted(room["players"], key=lambda item: item["seat"]):
        if not player["selected_box_id"]:
            continue
        box = get_box(room, player["selected_box_id"])
        if not box["opened"]:
            box["opened"] = True
        # 检查是否有裁判购买此玩家的箱子
        trade_found = None
        if "pending_trades" in room:
            for trade in room["pending_trades"]:
                if trade["seller_token"] == player["token"] and trade["seller_box_id"] == box["id"]:
                    trade_found = trade
                    break
        if trade_found:
            judge = next((p for p in room["players"] if p["token"] == trade_found["judge_token"]), None)
            if judge:
                if player["status"] != "sold":
                    # 结算时给裁判加回箱内金额（如果还没加过）
                    judge["balance"] += box["amount"]
                    judge["received_amount"] = (judge["received_amount"] or 0) + box["amount"]
                # 已出售的玩家不再获得箱内金额
                room["logs"].append(f"裁判{judge['code']}获得{player['code']}的{box['id']}号箱内{box['amount']}。")
            else:
                room["logs"].append(f"裁判（已离开）获得{player['code']}的{box['id']}号箱内{box['amount']}。")
        elif player["status"] == "active":
            player["balance"] += box["amount"]
            player["received_amount"] = (player["received_amount"] or 0) + box["amount"]
        room["settlement_sequence"].append(
            {
                "step": "open_player_box",
                "player": player["code"],
                "boxId": box["id"],
                "amount": box["amount"],
                "received": player["received_amount"],
            }
        )

    room["logs"].append("游戏结算完成。")


def serialize_room(room, token=None):
    reveal_all = room["phase"] == "finished"
    current = current_turn_player(room)
    selected_ids = {
        player["selected_box_id"]: player
        for player in room["players"]
        if player["selected_box_id"]
    }
    players = []
    for player in room["players"]:
        players.append(
            {
                "seat": player["seat"],
                "code": player["code"],
                "nickname": player["nickname"],
                "selectedBoxId": player["selected_box_id"],
                "balance": player["balance"],
                "status": player["status"],
                "openedHistory": player["opened_history"],
                "receivedAmount": player["received_amount"],
                "isYou": player["token"] == token,
                "hasPendingChoice": player["token"] in room["pending_choices"],
                "currentOffer": current_offer_for_player(room, player),
                "hasDecided": (
                    bool(room["current_round"])
                    and player["token"] in room["current_round"].get("decisions", {})
                ),
                "isJudge": player.get("is_judge", False),
            }
        )

    boxes = []
    for box in room["boxes"]:
        owner = selected_ids.get(box["id"])
        is_player_box = owner is not None
        show_amount = box["opened"] or reveal_all
        if room["phase"] == "reveal" and is_player_box:
            show_amount = box["opened"]
        boxes.append(
            {
                "id": box["id"],
                "opened": box["opened"] or reveal_all,
                "selectedBy": owner["code"] if owner else None,
                "amount": box["amount"] if show_amount else None,
            }
        )

    current_turn = None
    if room["phase"] == "reveal":
        if "reveal_order" in room and room["reveal_index"] < len(room["reveal_order"]):
            current_reveal = room["reveal_order"][room["reveal_index"]]
            current_turn = {
                "seat": current_reveal["seat"],
                "code": current_reveal["code"],
                "nickname": current_reveal["nickname"],
                "isYou": current_reveal["token"] == token,
                "miniRound": 1,
                "turn": 1,
            }
    elif current:
        current_turn = {
            "seat": current["seat"],
            "code": current["code"],
            "nickname": current["nickname"],
            "isYou": current["token"] == token,
            "miniRound": room["current_round"]["miniIndex"] + 1,
            "turn": room["current_round"]["turnIndex"] + 1,
        }

    offer_status = None
    if room["phase"] == "offer" and room["current_round"]:
        offered_tokens = {
            player["token"]
            for player in room["players"]
            if not player.get("is_judge")
            and any(
                offer["seat"] == player["seat"]
                for offer in room["current_round"].get("offers", [])
            )
        }
        decided_tokens = set(room["current_round"].get("decisions", {}))
        offer_status = {
            "total": len(offered_tokens),
            "decided": len(offered_tokens & decided_tokens),
        }

    return {
        "code": room["code"],
        "mode": "multi",
        "phase": room["phase"],
        "people": room["people"],
        "first": room["first"],
        "totalBoxes": room["total_boxes"],
        "players": players,
        "boxes": boxes,
        "amountBoard": amount_board(room["boxes"]),
        "round": room["round_number"],
        "currentRound": room["current_round"],
        "currentTurn": current_turn,
        "rounds": room["rounds"],
        "offerStatus": offer_status,
        "logs": room["logs"][-80:],
        "pendingChoiceCount": len(room["pending_choices"]),
        "nextRoundReady": room.get("next_round_ready", False),
        "nextRoundPlayers": list(room.get("next_round_players", set())),
        "smartOffer": room.get("current_round", {}).get("smart_offer") if room.get("current_round") else None,
        "allSold": room.get("current_round", {}).get("all_sold") if room.get("current_round") else False,
        "revealed": room.get("revealed", []),
        "startedAt": room["started_at"],
        "endedAt": room["ended_at"],
        "playedSeconds": (
            (room["ended_at"] or now_seconds()) - room["started_at"]
        ),
        "settlementSequence": room["settlement_sequence"],
        "boxAmounts": [
            {
                "boxId": box["id"],
                "amount": box["amount"],
            }
            for box in room["boxes"]
        ]
        if room["phase"] == "finished"
        else [],
    }
