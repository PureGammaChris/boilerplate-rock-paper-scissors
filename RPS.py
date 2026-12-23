def player(prev_play, opponent_history=[], state={}):
    beat = {"R": "P", "P": "S", "S": "R"}

    # 新一场比赛开始，清空历史状态
    if not prev_play:
        opponent_history.clear()
        state.clear()
        state["my_history"] = []
        state["opp_counts"] = {}
        state["abbey_counts"] = {a + b: 0 for a in "RPS" for b in "RPS"}
        state["scores"] = [0, 0, 0, 0]
        state["last_preds"] = None
        move = "R"
        state["my_history"].append(move)
        return move

    opponent_history.append(prev_play)
    my_hist = state["my_history"]
    opp_hist = opponent_history

    # 根据对手上一手实际出招更新 4 个预测器的得分
    if state["last_preds"] is not None:
        for i, pred in enumerate(state["last_preds"]):
            if pred == prev_play:
                state["scores"][i] += 1
            elif beat[pred] == prev_play:
                state["scores"][i] -= 1

    # 更新 abbey 统计的己方两步转移次数
    if len(my_hist) >= 2:
        last_two_me = my_hist[-2] + my_hist[-1]
        state["abbey_counts"][last_two_me] += 1

    # 预测器 1：针对周期性对手（如 quincy），用对手历史 4-gram
    opp_counts = state["opp_counts"]
    p_opp = "R"
    n = 4
    if len(opp_hist) > n:
        pattern = "".join(opp_hist[-(n + 1):])
        opp_counts[pattern] = opp_counts.get(pattern, 0) + 1
        key = "".join(opp_hist[-n:])
        p_opp = max("RPS", key=lambda m: opp_counts.get(key + m, 0))

    # 预测器 2：模拟 abbey（预测己方下一手并克制）
    last_me = my_hist[-1]
    abbey_pred_me = max("RPS", key=lambda m: state["abbey_counts"][last_me + m])
    p_abbey = beat[abbey_pred_me]

    # 预测器 3：模拟 kris（克制己方上一手）
    p_kris = beat[last_me]

    # 预测器 4：模拟 mrugesh（克制己方近 10 手最常出招）
    last_ten = my_hist[-10:]
    most_freq = max(set(last_ten), key=last_ten.count)
    p_mrugesh = beat[most_freq]

    preds = [p_opp, p_abbey, p_kris, p_mrugesh]
    state["last_preds"] = preds

    # 选历史得分最高的预测器，出克制招
    best_idx = max(range(len(preds)), key=lambda i: state["scores"][i])
    move = beat[preds[best_idx]]
    my_hist.append(move)
    return move
