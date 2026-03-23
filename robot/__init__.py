"""
机器人包，提供AI玩家功能。
"""
from .robot_player import RobotPlayer
from .trainable_strategy import TrainableBettingDecisionStrategy, TrainableStrategyConfig

__all__ = [
    'RobotPlayer',
    'TrainableBettingDecisionStrategy',
    'TrainableStrategyConfig',
]
