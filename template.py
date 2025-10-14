"""
Quant Challenge 2025

Algorithmic strategy template
"""

from enum import Enum
from typing import Optional, Dict
import time
import collections

class Side(Enum):
    BUY = 0
    SELL = 1

class Ticker(Enum):
    # TEAM_A (home team)
    TEAM_A = 0

def place_market_order(side: Side, ticker: Ticker, quantity: float) -> None:
    """Place a market order.
    
    Parameters
    ----------
    side
        Side of order to place
    ticker
        Ticker of order to place
    quantity
        Quantity of order to place
    """
    return

def place_limit_order(side: Side, ticker: Ticker, quantity: float, price: float, ioc: bool = False) -> int:
    """Place a limit order.
    
    Parameters
    ----------
    side
        Side of order to place
    ticker
        Ticker of order to place
    quantity
        Quantity of order to place
    price
        Price of order to place
    ioc
        Immediate or cancel flag (FOK)

    Returns
    -------
    order_id
        Order ID of order placed
    """
    return 0

def cancel_order(ticker: Ticker, order_id: int) -> bool:
    """Cancel an order.
    
    Parameters
    ----------
    ticker
        Ticker of order to cancel
    order_id
        Order ID of order to cancel

    Returns
    -------
    success
        True if order was cancelled, False otherwise
    """
    return 0

class Strategy:
    """
    implement probability nodel for basketball game,
    
    code logic:
    1. probability model: calculates 'fair value' based on current score difference and time remaining.
    bigger lead or less time reaming makes the lead more significant.
    2. order book management: maintains a complete local copy of order book for ticker.team_a
    3. market making: continuously places new bid and ask orders around its calculated fair value,
    aiming to capture the spread.
    4. dynamic quoting: whenever a game event occurs, it recalculates its fair value, cancels its old orders, 
    and places new, more accurate ones
    5. rate limiting: it carefully tracks its order placements to ensure it stays within the 30orders/min limit.
    
    """

    def reset_state(self) -> None:
        """Reset the state of the strategy to the start of game position.
        
        Since the sandbox execution can start mid-game, we recommend creating a
        function which can be called from __init__ and on_game_event_update (END_GAME).

        Note: In production execution, the game will start from the beginning
        and will not be replayed.

        reset the state of startegy, called at start and end of a game
        """
        # order book state
        self.bids: Dict[float, float] = {}
        self.asks: Dict[float, float] = {}

        # game and model state
        # calculated fair value price for the home team winning
        self.fair_value: float = 50.0
        self.game_time_seconds: float = 2400.0

        # account and order state
        self.position: float = 0.0
        self.my_active_orders: Dict[int, Dict] = {}

        # rate limiting state
        # queue to store timestamps of recent orders
        self.order_timestamps: collections.deque = collections.deque()


    def __init__(self) -> None:
        """Your initialization code goes here."""
        self.reset_state()

        # strategy configuration
        # spread (in dollars) to place around our fair value
        self.quote_spread = 2.0
        # size of each order we place
        self.order_quantity = 1.0
        # max number of orders to place per min
        self.rate_limit_max_orders = 29 # stay just under the limit

    def _can_place_order(self) -> bool:
        # checks if placing new order will violate the rate limit
        current_time = time.time()
        # removes timestamps older than 60s from left of the queue
        while self.order_timestamps and current_time - self.order_timestamps[0] > 60:
            self.order_timestamps.popleft()
        return len(self.order_timestamps) < self.rate_limit_max_orders
    
    def _place_order(self, side: Side, ticker: Ticker, quantity: float, price: float) -> None:
        # a helper function to place an order and handle rate limit
        if self._can_place_order():
            order_id = place_limit_order(side, ticker, quantity, price)
            if order_id > 0:
                self.order_timestamps.append(time.time())
                self.my_active_orders[order_id] = {
                    "side": side, "quantity": quantity, "price": price
                }
        else:
            print("rate limit reached, cant place order")
    
    def _cancel_all_orders(self) -> None:
        # cancels all currently active limit orders
        if not self.my_active_orders:
            return
        
        # create copy of keys as dictionary will be modified during iteration
        for order_id in list(self.my_active_orders.keys()):
            if cancel_order(Ticker.TEAM_A, order_id):
                del self.my_active_orders[order_id]
    
    def _get_best_bid_ask(self) -> tuple[float | None, float | None]:
        # gets best bid and ask from the local order book
        best_bid = max(self.bids.keys()) if self.bids else None
        best_ask = min(self.asks.keys()) if self.asks else None
        return best_bid, best_ask

    def _update_fair_value(self, home_score: int, away_score: int, time_seconds: float) -> None:
        # calculates win probability of home team.
        # simple model where value of a lead increases as game time decreases
        if time_seconds <= 0:
            self.fair_value = 100.0 if home_score > away_score else 0.0
            return
        score_diff = home_score - away_score
        #
        time_factor = (2400-time_seconds)/2400
        #
        prob_adjustment = score_diff*2.5*(1+time_factor)
        #
        fair_probability = 0.5 + (prob_adjustment/100.0)
        #
        self.fair_value=max(0.0, min(100.0, fair_probability*100))

    def _execute_trading_logic(self) -> None:
        # core market-making logic. cancels old orders and places new ones based on the updated fair value
        #
        self._cancel_all_orders()
        #
        my_bid_price = round(self.fair_value - self.quote_spread/2.0,1)
        my_ask_price = round(self.fair_value + self.quote_spread/2.0,1)
        #
        my_bid_price = max(0.0, min(100.0, my_bid_price))
        my_ask_price = max(0.0, min(100.0, my_ask_price))
        #
        self._place_order(Side.BUY, Ticker.TEAM_A, self.order_quantity, my_bid_price)
        self._place_order(Side.SELL, Ticker.TEAM_A, self.order_quantity, my_ask_price)

    def on_trade_update(
        self, ticker: Ticker, side: Side, quantity: float, price: float
    ) -> None:
        """Called whenever two orders match. Could be one of your orders, or two other people's orders.
        Parameters
        ----------
        ticker
            Ticker of orders that were matched
        side:
            Side of orders that were matched
        quantity
            Volume traded
        price
            Price that trade was executed at
        """
        print(f"Python Trade update: {ticker} {side} {quantity} shares @ {price}")
        pass

    def on_orderbook_update(
        self, ticker: Ticker, side: Side, quantity: float, price: float
    ) -> None:
        """Called whenever the orderbook changes. This could be because of a trade, or because of a new order, or both.
        Parameters
        ----------
        ticker
            Ticker that has an orderbook update
        side
            Which orderbook was updated
        price
            Price of orderbook that has an update
        quantity
            Volume placed into orderbook
        """
        book = self.bids if side == Side.BUY else self.asks
        if quantity == 0:
            if price in book:
                del book[price]
        else:
            book[price] = quantity
    
    def on_orderbook_snapshot(self, ticker: Ticker, bids: list, asks: list) -> None:
        # called periodically with a complete snapshot of the orderbook
        self.bids = {price: qty for price, qty in bids}
        self.asks = {price: qty for price, qty in asks}
        #
        self._execute_trading_logic()

    def on_account_update(
        self,
        ticker: Ticker,
        side: Side,
        price: float,
        quantity: float,
        capital_remaining: float,
    ) -> None:
        """Called whenever one of your orders is filled.
        Parameters
        ----------
        ticker
            Ticker of order that was fulfilled
        side
            Side of order that was fulfilled
        price
            Price that order was fulfilled at
        quantity
            Volume of order that was fulfilled
        capital_remaining
            Amount of capital after fulfilling order
        """
        print(f"filled: {side} {quantity} shares of {ticker} @ {price}")
        if side == Side.BUY:
            self.position += quantity
        else:
            self.position -= quantity
        # clean up filled order from active list
        # simplified cleanup, a robust system would match by order id
        for order_id, order_details in list(self.my_active_orders.items()):
            if order_details["side"] == side and order_details["price"] == price:
                del self.my_active_orders[order_id]
                break

    def on_game_event_update(self,
                           event_type: str,
                           home_away: str,
                           home_score: int,
                           away_score: int,
                           player_name: Optional[str],
                           substituted_player_name: Optional[str],
                           shot_type: Optional[str],
                           assist_player: Optional[str],
                           rebound_type: Optional[str],
                           coordinate_x: Optional[float],
                           coordinate_y: Optional[float],
                           time_seconds: Optional[float]
        ) -> None:
        """Called whenever a basketball game event occurs.
        Parameters
        ----------
        event_type
            Type of event that occurred
        home_score
            Home team score after event
        away_score
            Away team score after event
        player_name (Optional)
            Player involved in event
        substituted_player_name (Optional)
            Player being substituted out
        shot_type (Optional)
            Type of shot
        assist_player (Optional)
            Player who made the assist
        rebound_type (Optional)
            Type of rebound
        coordinate_x (Optional)
            X coordinate of shot location in feet
        coordinate_y (Optional)
            Y coordinate of shot location in feet
        time_seconds (Optional)
            Game time remaining in seconds
        """

        print(f"{event_type} {home_score} - {away_score}")
        if time_seconds is not None:
            self.game_time_seconds = time_seconds
        
        if event_type == "END_GAME":
            # IMPORTANT: Highly recommended to call reset_state() when the
            # game ends. See reset_state() for more details.
            self._cancel_all_orders()
            self.reset_state()
            return

        # any significant game event should trigger a re-evaluation
        self._update_fair_value(home_score, away_score, self.game_time_seconds)
        self._execute_trading_logic()