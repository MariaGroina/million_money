import json

from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_GET, require_POST

from .history import load_all_history, save_game_history

from .engine import (
    reset_room,
    GameError,
    STATE_LOCK,
    choose_multi_box,
    create_room,
    create_single_game,
    decide_multi_offer,
    decide_single_offer,
    join_room,
    join_next_round,
    open_multi_box,
    open_next_round,
    open_single_box,
    require_room,
    require_single,
    reveal_single_box,
    select_single_box,
    serialize_room,
    serialize_single,
    submit_judge_offer,
)


def read_json(request):
    if not request.body:
        return {}
    try:
        return json.loads(request.body.decode("utf-8"))
    except json.JSONDecodeError:
        raise GameError("请求数据不是有效的JSON")


def ok(payload=None):
    data = {"ok": True}
    if payload:
        data.update(payload)
    return JsonResponse(data)


def fail(error, status=400):
    return JsonResponse({"ok": False, "error": str(error)}, status=status)


@csrf_exempt
@require_POST
def single_start(request):
    try:
        with STATE_LOCK:
            game = create_single_game()
            return ok({"game": serialize_single(game)})
    except GameError as error:
        return fail(error)


@require_GET
def single_detail(request, game_id):
    try:
        with STATE_LOCK:
            return ok({"game": serialize_single(require_single(game_id))})
    except GameError as error:
        return fail(error, status=404)


@csrf_exempt
@require_POST
def single_select(request, game_id):
    try:
        payload = read_json(request)
        with STATE_LOCK:
            game = select_single_box(game_id, payload.get("boxId"))
            return ok({"game": serialize_single(game)})
    except GameError as error:
        return fail(error)


@csrf_exempt
@require_POST
def single_open(request, game_id):
    try:
        payload = read_json(request)
        with STATE_LOCK:
            game = open_single_box(game_id, payload.get("boxId"))
            return ok({"game": serialize_single(game)})
    except GameError as error:
        return fail(error)


@csrf_exempt
@require_POST
def single_decision(request, game_id):
    try:
        payload = read_json(request)
        with STATE_LOCK:
            game = decide_single_offer(game_id, bool(payload.get("accept")))
            if game["phase"] == "finished":
                save_game_history(game)
            return ok({"game": serialize_single(game)})
    except GameError as error:
        return fail(error)


@require_GET
def history_list(request):
    try:
        return ok({"history": load_all_history()})
    except Exception as error:
        return fail(error)


@csrf_exempt
@require_POST
def single_reveal(request, game_id):
    try:
        payload = read_json(request)
        with STATE_LOCK:
            game = reveal_single_box(game_id, payload.get("boxId"))
            return ok({"game": serialize_single(game)})
    except GameError as error:
        return fail(error)


@csrf_exempt
@require_POST
def room_create(request):
    try:
        payload = read_json(request)
        with STATE_LOCK:
            room, player = create_room(
                payload.get("nickname"),
                payload.get("people"),
                payload.get("first"),
                payload.get("code"),
            )
            return ok(
                {
                    "room": serialize_room(room, player["token"]),
                    "token": player["token"],
                }
            )
    except GameError as error:
        return fail(error)


@csrf_exempt
@require_POST
def room_join(request):
    try:
        payload = read_json(request)
        with STATE_LOCK:
            room, player = join_room(payload.get("code"), payload.get("nickname"))
            return ok(
                {
                    "room": serialize_room(room, player["token"]),
                    "token": player["token"],
                }
            )
    except GameError as error:
        return fail(error)


@require_GET
def room_detail(request, code):
    try:
        token = request.GET.get("token")
        with STATE_LOCK:
            return ok({"room": serialize_room(require_room(code), token)})
    except GameError as error:
        return fail(error, status=404)


@csrf_exempt
@require_POST
def room_select(request, code):
    try:
        payload = read_json(request)
        with STATE_LOCK:
            room = choose_multi_box(
                code,
                payload.get("token"),
                payload.get("boxId"),
            )
            return ok({"room": serialize_room(room, payload.get("token"))})
    except GameError as error:
        return fail(error)


@csrf_exempt
@require_POST
def room_open(request, code):
    try:
        payload = read_json(request)
        with STATE_LOCK:
            room = open_multi_box(
                code,
                payload.get("token"),
                payload.get("boxId"),
            )
            return ok({"room": serialize_room(room, payload.get("token"))})
    except GameError as error:
        return fail(error)
    except Exception as error:
        import traceback, sys
        traceback.print_exc(file=sys.stderr)
        return fail(error)



@csrf_exempt
@require_POST
def room_reset(request, code):
    try:
        payload = read_json(request)
        token = payload.get("token") or request.GET.get("token") or ""
        with STATE_LOCK:
            room = reset_room(code, token)
            return ok({"room": serialize_room(room, token)})
    except GameError as error:
        return fail(error)


@csrf_exempt
@require_POST
def room_open_next_round(request, code):
    try:
        payload = read_json(request)
        with STATE_LOCK:
            room = open_next_round(code, payload.get("token"))
            return ok({"room": serialize_room(room, payload.get("token"))})
    except GameError as error:
        return fail(error)


@csrf_exempt
@require_POST
def room_join_next_round(request, code):
    try:
        payload = read_json(request)
        with STATE_LOCK:
            room = join_next_round(code, payload.get("token"))
            return ok({"room": serialize_room(room, payload.get("token"))})
    except GameError as error:
        return fail(error)


@csrf_exempt
@require_POST
def room_decision(request, code):
    try:
        payload = read_json(request)
        with STATE_LOCK:
            room = decide_multi_offer(
                code,
                payload.get("token"),
                bool(payload.get("accept")),
            )
            return ok({"room": serialize_room(room, payload.get("token"))})
    except GameError as error:
        return fail(error)


@csrf_exempt
@require_POST
def room_judge_offer(request, code):
    try:
        payload = read_json(request)
        with STATE_LOCK:
            room = submit_judge_offer(
                code,
                payload.get("token"),
                payload.get("amount"),
            )
            return ok({"room": serialize_room(room, payload.get("token"))})
    except GameError as error:
        return fail(error)
