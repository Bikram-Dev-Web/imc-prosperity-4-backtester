import json
from typing import Any, List, Dict
from datamodel import Listing, Observation, Order, OrderDepth, ProsperityEncoder, Symbol, Trade, TradingState

# =================================================================================
# 1. THE REQUIRED LOGGER CLASS (Do not change this)
# =================================================================================
class Logger:
    def __init__(self) -> None:
        self.logs = ""
        self.max_log_length = 3750

    def print(self, *objects: Any, sep: str = " ", end: str = "\n") -> None:
        self.logs += sep.join(map(str, objects)) + end

    def flush(self, state: TradingState, orders: dict[Symbol, list[Order]], conversions: int, trader_data: str) -> None:
        base_length = len(
            self.to_json(
                [
                    self.compress_state(state, ""),
                    self.compress_orders(orders),
                    conversions,
                    "",
                    "",
                ]
            )
        )

        max_item_length = (self.max_log_length - base_length) // 3

        print(
            self.to_json(
                [
                    self.compress_state(state, self.truncate(state.traderData, max_item_length)),
                    self.compress_orders(orders),
                    conversions,
                    self.truncate(trader_data, max_item_length),
                    self.truncate(self.logs, max_item_length),
                ]
            )
        )

        self.logs = ""

    def compress_state(self, state: TradingState, trader_data: str) -> list[Any]:
        return [
            state.timestamp,
            trader_data,
            self.compress_listings(state.listings),
            self.compress_order_depths(state.order_depths),
            self.compress_trades(state.own_trades),
            self.compress_trades(state.market_trades),
            state.position,
            self.compress_observations(state.observations),
        ]

    def compress_listings(self, listings: dict[Symbol, Listing]) -> list[list[Any]]:
        compressed = []
        for listing in listings.values():
            compressed.append([listing.symbol, listing.product, listing.denomination])
        return compressed

    def compress_order_depths(self, order_depths: dict[Symbol, OrderDepth]) -> dict[Symbol, list[Any]]:
        compressed = {}
        for symbol, order_depth in order_depths.items():
            compressed[symbol] = [order_depth.buy_orders, order_depth.sell_orders]
        return compressed

    def compress_trades(self, trades: dict[Symbol, list[Trade]]) -> list[list[Any]]:
        compressed = []
        for arr in trades.values():
            for trade in arr:
                compressed.append(
                    [
                        trade.symbol,
                        trade.price,
                        trade.quantity,
                        trade.buyer,
                        trade.seller,
                        trade.timestamp,
                    ]
                )
        return compressed

    def compress_observations(self, observations: Observation) -> list[Any]:
        conversion_observations = {}
        for product, observation in observations.conversionObservations.items():
            conversion_observations[product] = [
                observation.bidPrice,
                observation.askPrice,
                observation.transportFees,
                observation.exportTariff,
                observation.importTariff,
                observation.sugarPrice,
                observation.sunlightIndex,
            ]
        return [observations.plainValueObservations, conversion_observations]

    def compress_orders(self, orders: dict[Symbol, list[Order]]) -> list[list[Any]]:
        compressed = []
        for arr in orders.values():
            for order in arr:
                compressed.append([order.symbol, order.price, order.quantity])
        return compressed

    def to_json(self, value: Any) -> str:
        return json.dumps(value, cls=ProsperityEncoder, separators=(",", ":"))

    def truncate(self, value: str, max_length: int) -> str:
        lo, hi = 0, min(len(value), max_length)
        out = ""
        while lo <= hi:
            mid = (lo + hi) // 2
            candidate = value[:mid]
            if len(candidate) < len(value):
                candidate += "..."
            encoded_candidate = json.dumps(candidate)
            if len(encoded_candidate) <= max_length:
                out = candidate
                lo = mid + 1
            else:
                hi = mid - 1
        return out

logger = Logger()

# =================================================================================
# 2. YOUR TRADING BOT (Now wrapped with the Logger)
# =================================================================================
class Trader:
    def __init__(self):
        self.POSITION_LIMITS = {
            "EMERALDS": 20,
            "TOMATOES": 20
        }
        self.SMA_WINDOW = 20 

    def run(self, state: TradingState) -> tuple[Dict[str, List[Order]], int, str]:
        result = {}
        conversions = 0
        
        # Load memory
        try:
            trader_data_dict = json.loads(state.traderData) if state.traderData else {}
        except Exception:
            trader_data_dict = {}
            
        if "TOMATOES_HISTORY" not in trader_data_dict:
            trader_data_dict["TOMATOES_HISTORY"] = []

        for product in state.order_depths:
            order_depth: OrderDepth = state.order_depths[product]
            orders: List[Order] = []
            
            limit = self.POSITION_LIMITS.get(product, 20)
            current_position = state.position.get(product, 0)
            
            # --- EMERALDS STRATEGY ---
            if product == "EMERALDS":
                if len(order_depth.sell_orders) > 0:
                    best_ask = min(order_depth.sell_orders.keys())
                    best_ask_vol = order_depth.sell_orders[best_ask]
                    if best_ask < 10000:
                        buy_vol = min(limit - current_position, abs(best_ask_vol))
                        if buy_vol > 0:
                            orders.append(Order(product, best_ask, buy_vol))
                            current_position += buy_vol 

                if len(order_depth.buy_orders) > 0:
                    best_bid = max(order_depth.buy_orders.keys())
                    best_bid_vol = order_depth.buy_orders[best_bid]
                    if best_bid > 10000:
                        sell_vol = max(-limit - current_position, -best_bid_vol) 
                        if sell_vol < 0:
                            orders.append(Order(product, best_bid, sell_vol))
                            current_position += sell_vol
                
                buy_room = limit - current_position
                if buy_room > 0:
                    orders.append(Order(product, 9996, buy_room))
                sell_room = -limit - current_position
                if sell_room < 0:
                    orders.append(Order(product, 10004, sell_room))

            # --- TOMATOES STRATEGY ---
            if product == "TOMATOES":
                if len(order_depth.sell_orders) > 0 and len(order_depth.buy_orders) > 0:
                    best_ask = min(order_depth.sell_orders.keys())
                    best_bid = max(order_depth.buy_orders.keys())
                    mid_price = (best_ask + best_bid) / 2
                    
                    trader_data_dict["TOMATOES_HISTORY"].append(mid_price)
                    
                    if len(trader_data_dict["TOMATOES_HISTORY"]) > self.SMA_WINDOW:
                        trader_data_dict["TOMATOES_HISTORY"].pop(0)
                        
                    if len(trader_data_dict["TOMATOES_HISTORY"]) == self.SMA_WINDOW:
                        sma = sum(trader_data_dict["TOMATOES_HISTORY"]) / self.SMA_WINDOW
                        
                        # Use logger.print() instead of regular print() for debugging
                        logger.print(f"TOMATOES - Mid: {mid_price}, SMA: {sma}")
                        
                        if best_ask < sma - 1.5:
                            buy_vol = limit - current_position
                            if buy_vol > 0:
                                orders.append(Order(product, best_ask, buy_vol))
                        elif best_bid > sma + 1.5:
                            sell_vol = -limit - current_position
                            if sell_vol < 0:
                                orders.append(Order(product, best_bid, sell_vol))

            result[product] = orders

        # Save memory
        trader_data = json.dumps(trader_data_dict)
        
        # CRITICAL: Flush the logs before returning!
        logger.flush(state, result, conversions, trader_data)
        
        return result, conversions, trader_data