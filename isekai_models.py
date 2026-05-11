#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""异世界转生游戏数据模型"""
import json
from copy import deepcopy
from isekai_config import *
import logging
import datetime

# 日志配置
logging.basicConfig(
    filename='game.log',
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    encoding='utf-8'
)
logger = logging.getLogger(__name__)

class Skill:
    """技能类"""
    def __init__(self, skill_data):
        self.id = skill_data["id"]
        self.name = skill_data["name"]
        self.type = skill_data["type"]
        self.require = skill_data["require"]
        self.effect = skill_data["effect"]
        self.description = skill_data["description"]
    
    def can_learn(self, player):
        """检查玩家是否满足学习条件"""
        for attr, required in self.require.items():
            if attr == "等级":
                if player.level < required:
                    return False
            elif attr in player.attributes:
                if player.attributes[attr] < required:
                    return False
            elif hasattr(player, attr):
                if getattr(player, attr) != required:
                    return False
        return True
    
    def use(self, player, target=None):
        """使用技能"""
        if self.type == "主动":
            cost = self.effect.get("消耗", 0)
            if player.mp < cost:
                return False, "魔力不足，无法使用技能！"
            player.mp -= cost
            
        # 处理技能效果
        msg = f"你使用了{self.name}！{self.description}"
        logger.info(f"玩家使用技能：{self.name}")
        return True, msg
    
    def to_dict(self):
        return {
            "id": self.id,
            "name": self.name,
            "type": self.type,
            "description": self.description
        }

class NPC:
    """NPC类"""
    def __init__(self, npc_id, name, description, personality, background, relationship=0):
        self.npc_id = npc_id
        self.name = name
        self.description = description
        self.personality = personality
        self.background = background
        self.relationship = relationship
        self.relationship_levels = [
            (-100, "死敌"),
            (-50, "敌对"),
            (-10, "冷淡"),
            (0, "陌生"),
            (20, "友好"),
            (50, "亲密"),
            (80, "挚友"),
            (100, "生死之交")
        ]
    
    def get_relationship_level(self):
        """获取关系等级"""
        for value, level in reversed(self.relationship_levels):
            if self.relationship >= value:
                return level
        return "陌生"
    
    def change_relationship(self, value):
        """改变关系值"""
        self.relationship += value
        if self.relationship > 100:
            self.relationship = 100
        if self.relationship < -100:
            self.relationship = -100
        logger.info(f"与{self.name}的关系变为：{self.relationship}")
    
    def to_dict(self):
        return {
            "npc_id": self.npc_id,
            "name": self.name,
            "relationship": self.relationship,
            "relationship_level": self.get_relationship_level()
        }

class Player:
    """玩家类"""
    def __init__(self, data=None):
        if data:
            self.__dict__.update(data)
            # 反序列化技能
            if "skills" in data and data["skills"]:
                loaded_skills = []
                for skill_dict in data["skills"]:
                    # 从技能树查找完整技能数据
                    for tree in SKILL_TREES.values():
                        for skill_data in tree["skills"]:
                            if skill_data["id"] == skill_dict["id"]:
                                loaded_skills.append(Skill(skill_data))
                                break
                    self.skills = loaded_skills
        else:
            self.__dict__.update(deepcopy(DEFAULT_PLAYER))
            self.is_reincarnator = True  # 转生者标记
    
    def add_exp(self, exp):
        """增加经验值"""
        # 转生者经验加成
        if hasattr(self, 'is_reincarnator') and self.is_reincarnator:
            exp = int(exp * 1.5)
        
        self.exp += exp
        level_up = False
        while self.exp >= self.level * EXP_PER_LEVEL:
            self.exp -= self.level * EXP_PER_LEVEL
            self.level += 1
            self.skill_points += 3
            self.hp = self.attributes["体质"] * 10
            self.mp = self.attributes["智力"] * 5
            level_up = True
            logger.info(f"玩家升级到{self.level}级")
        
        if level_up:
            return True, f"恭喜你升级到{self.level}级！获得3点技能点！"
        return False, f"获得{exp}点经验值，当前经验：{self.exp}/{self.level * EXP_PER_LEVEL}"
    
    def learn_skill(self, skill):
        """学习技能"""
        if not skill.can_learn(self):
            return False, "你不满足学习该技能的条件！"
        
        if any(s.id == skill.id for s in self.skills):
            return False, "你已经学会了这个技能！"
        
        if self.skill_points < 1:
            return False, "技能点不足，无法学习技能！"
        
        self.skill_points -= 1
        self.skills.append(skill)
        logger.info(f"玩家学习技能：{skill.name}")
        return True, f"成功学会技能：{skill.name}！"
    
    def change_relationship(self, npc_id, value):
        """改变与NPC的关系"""
        if npc_id not in self.relationship:
            self.relationship[npc_id] = 0
        self.relationship[npc_id] += value
        if self.relationship[npc_id] > 100:
            self.relationship[npc_id] = 100
        if self.relationship[npc_id] < -100:
            self.relationship[npc_id] = -100
    
    def get_available_skills(self):
        """获取所有可学习的技能"""
        available = []
        for tree_name, tree in SKILL_TREES.items():
            for skill_data in tree["skills"]:
                skill = Skill(skill_data)
                if skill.can_learn(self) and not any(s.id == skill.id for s in self.skills):
                    available.append((tree_name, skill))
        return available
    
    def to_dict(self):
        """序列化到字典"""
        return {
            "name": self.name,
            "race": self.race,
            "level": self.level,
            "exp": self.exp,
            "hp": self.hp,
            "mp": self.mp,
            "attributes": self.attributes,
            "skill_points": self.skill_points,
            "skills": [skill.to_dict() for skill in self.skills],
            "faction": self.faction,
            "reputation": self.reputation,
            "relationship": self.relationship,
            "inventory": self.inventory,
            "current_node": self.current_node,
            "choices_made": self.choices_made,
            "quests": self.quests,
            "ending": self.ending,
            "auto_save": self.auto_save,
            "is_reincarnator": getattr(self, 'is_reincarnator', True)
        }

class StoryNode:
    """剧情节点类"""
    def __init__(self, node_id, title, content, choices=None, on_enter=None, on_leave=None):
        self.node_id = node_id
        self.title = title
        self.content = content
        self.choices = choices or []
        self.on_enter = on_enter
        self.on_leave = on_leave
        self.flags = {}
    
    def enter(self, player):
        """进入节点"""
        logger.info(f"进入剧情节点：{self.node_id}")
        if self.on_enter:
            try:
                self.on_enter(player)
            except Exception as e:
                logger.error(f"节点{self.node_id}的on_enter执行错误：{str(e)}")
        
        # 自动存档
        if player.auto_save:
            from isekai_systems import save_game
            save_game(player, slot=0, auto=True)
        
        return self.content
    
    def get_available_choices(self, player):
        """获取可用选项"""
        available = []
        for choice in self.choices:
            if "condition" not in choice or choice["condition"](player):
                available.append(choice)
        return available
    
    def to_dict(self):
        return {
            "node_id": self.node_id,
            "title": self.title,
            "choices_count": len(self.choices)
        }

class Quest:
    """任务类"""
    def __init__(self, quest_id, title, description, objectives, reward, is_main=False):
        self.quest_id = quest_id
        self.title = title
        self.description = description
        self.objectives = objectives
        self.reward = reward
        self.is_main = is_main
        self.status = "in_progress"  # in_progress, completed, failed
        self.progress = {}
    
    def update_progress(self, objective, value=1):
        """更新任务进度"""
        if objective not in self.progress:
            self.progress[objective] = 0
        self.progress[objective] += value
        
        # 检查是否完成
        completed = True
        for obj, required in self.objectives.items():
            if self.progress.get(obj, 0) < required:
                completed = False
                break
        
        if completed:
            self.status = "completed"
            return True, f"任务「{self.title}」已完成！"
        return False, f"任务进度更新：{self.progress.get(objective, 0)}/{self.objectives[objective]}"
    
    def get_reward(self, player):
        """领取奖励"""
        if self.status != "completed":
            return False, "任务还未完成！"
        
        # 处理奖励
        if "exp" in self.reward:
            player.add_exp(self.reward["exp"])
        if "items" in self.reward:
            player.inventory.extend(self.reward["items"])
        if "skill_points" in self.reward:
            player.skill_points += self.reward["skill_points"]
        if "attributes" in self.reward:
            for attr, value in self.reward["attributes"].items():
                player.attributes[attr] += value
        
        logger.info(f"玩家完成任务：{self.title}")
        return True, f"获得任务奖励：{self.reward}"
