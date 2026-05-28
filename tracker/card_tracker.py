"""卡池追踪器 — 统计已出现卡牌，计算剩余。

TFT 共享卡池机制:
  所有玩家从同一个英雄池中抽取卡牌，每张卡有固定总数。
  例如 1 费卡"辛吉德"共 30 张，对手每拿走一张，你抽到的概率就降低。
  本模块跟踪已出现的卡牌，实时计算每张卡的剩余数量和概率。
"""

from config import POOL_COUNT, CLASS_NAMES, CHAMPION_COST


class CardTracker:
    """追踪每局卡池状态 — 记录已出现卡牌，计算每张卡的剩余数量"""

    def __init__(self):
        self.cost_map: dict[str, int] = dict(CHAMPION_COST)  # {英雄名: 费用}
        self.seen: dict[str, int] = {}  # {英雄名: 已出现次数}
        self._warned_unknown: set[str] = set()  # 只对未知卡牌警告一次
        self.reset()

    def reset(self):
        """新一局开始，清空计数"""
        self.seen = {name: 0 for name in CLASS_NAMES}

    def record(self, class_name: str, count: int = 1):
        """记录某张卡牌在商店/棋盘出现（每出现一次 count+1）"""
        if class_name in self.seen:
            self.seen[class_name] += count
        elif class_name not in self._warned_unknown:
            self._warned_unknown.add(class_name)
            print(f"[追踪器] 警告: 未知卡牌 '{class_name}'，请在 config.CHAMPION_COST 中添加")

    def remaining(self, class_name: str) -> int:
        """计算某张卡牌在公共池中还有多少张"""
        cost = self.cost_map.get(class_name)
        if cost is None:
            return 0
        total = POOL_COUNT[cost]["total_per_champ"]
        return max(0, total - self.seen.get(class_name, 0))

    def cost_summary(self) -> dict[int, dict]:
        """按费用等级汇总卡池状态。

        Returns:
            {1: {total_pool, seen, remaining, champs: {英雄名: 剩余数}}, 2: ..., ...}
        """
        summary = {}
        for cost in [1, 2, 3, 4, 5]:
            champs = [n for n, c in self.cost_map.items() if c == cost]
            # 该费用等级的总卡池 = 单卡数量 × 英雄数
            total_pool = POOL_COUNT[cost]["total_per_champ"] * POOL_COUNT[cost]["champ_count"]
            seen_total = sum(self.seen.get(n, 0) for n in champs)
            summary[cost] = {
                "total_pool": total_pool,
                "seen": seen_total,
                "remaining": total_pool - seen_total,
                "champs": {n: self.remaining(n) for n in champs},
            }
        return summary
