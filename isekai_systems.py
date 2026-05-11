#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""异世界转生游戏系统功能"""
import json
import os
import time
from isekai_models import Player, logger
from isekai_config import *

SAVE_DIR = "isekai_saves"

def init_save_dir():
    """初始化存档目录"""
    if not os.path.exists(SAVE_DIR):
        os.makedirs(SAVE_DIR)

def save_game(player, slot=1, auto=False):
    """保存游戏"""
    init_save_dir()
    if auto:
        save_path = os.path.join(SAVE_DIR, f"auto_save.json")
    else:
        save_path = os.path.join(SAVE_DIR, f"save_{slot}.json")
    
    try:
        with open(save_path, "w", encoding="utf-8") as f:
            json.dump(player.to_dict(), f, ensure_ascii=False, indent=2)
        logger.info(f"游戏已保存到：{save_path}")
        return True, f"游戏已成功保存{'(自动存档)' if auto else ''}！"
    except Exception as e:
        logger.error(f"保存游戏失败：{str(e)}")
        return False, f"保存失败：{str(e)}"

def load_game(slot=1, auto=False):
    """加载游戏"""
    if auto:
        save_path = os.path.join(SAVE_DIR, f"auto_save.json")
    else:
        save_path = os.path.join(SAVE_DIR, f"save_{slot}.json")
    
    if not os.path.exists(save_path):
        return None, f"存档不存在！"
    
    try:
        with open(save_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        player = Player(data)
        logger.info(f"加载存档成功：{save_path}")
        return player, f"成功加载存档！"
    except Exception as e:
        logger.error(f"加载存档失败：{str(e)}")
        return None, f"存档损坏：{str(e)}"

def get_save_list():
    """获取存档列表"""
    init_save_dir()
    saves = []
    for i in range(1, 11):  # 10个手动存档位
        save_path = os.path.join(SAVE_DIR, f"save_{i}.json")
        if os.path.exists(save_path):
            mtime = os.path.getmtime(save_path)
            saves.append((i, mtime, "手动存档"))
    
    auto_save = os.path.join(SAVE_DIR, "auto_save.json")
    if os.path.exists(auto_save):
        mtime = os.path.getmtime(auto_save)
        saves.append((0, mtime, "自动存档"))
    
    return sorted(saves, key=lambda x: x[1], reverse=True)

def render_ui(player, content="", width=80):
    """渲染响应式UI，自适应终端宽度"""
    try:
        # 尝试获取终端宽度
        terminal_size = os.get_terminal_size()
        width = min(terminal_size.columns, 120)
    except:
        pass
    
    os.system('cls' if os.name == 'nt' else 'clear')
    print("="*width)
    header = f"异世界转生 · 文字冒险  |  姓名：{player.name}  |  等级：{player.level}级"
    header2 = f"HP：{player.hp}/{player.attributes['体质']*10}  |  MP：{player.mp}/{player.attributes['智力']*5}  |  技能点：{player.skill_points}"
    print(f"{header:^{width}}")
    print(f"{header2:^{width}}")
    print("="*width)
    
    if content:
        # 自动换行
        import textwrap
        wrapped_content = textwrap.fill(content, width=width-4)
        print(wrapped_content)
        print("-"*width)

def show_player_status(player):
    """显示玩家状态"""
    render_ui(player, "【角色属性】")
    
    print(f"\n种族：{player.race}  |  阵营：{player.faction if player.faction else '无'}")
    print(f"经验：{player.exp}/{player.level * EXP_PER_LEVEL}")
    
    print("\n基础属性：")
    for attr, value in player.attributes.items():
        print(f"  {attr}: {value}")
    
    print("\n已学技能：")
    if player.skills:
        for i, skill in enumerate(player.skills, 1):
            print(f"  [{i}] {skill.name} ({skill.type})：{skill.description}")
    else:
        print("  暂无技能")
    
    print("\n可学习技能：")
    available_skills = player.get_available_skills()
    if available_skills:
        for tree_name, skill in available_skills:
            print(f"  [{tree_name}] {skill.name}：{skill.description}")
    else:
        print("  没有可学习的技能")
    
    print("\n背包：")
    if player.inventory:
        for item in player.inventory:
            print(f"  - {item}")
    else:
        print("  背包为空")
    
    print("\n关系：")
    if player.relationship:
        for npc_id, value in player.relationship.items():
            level = "友好" if value > 20 else "冷淡" if value < 0 else "陌生"
            print(f"  {npc_id}: {value} ({level})")
    else:
        print("  暂无关系")
    
    input("\n按回车返回游戏...")

def battle(player, enemy):
    """战斗系统"""
    render_ui(player, f"【战斗开始】你遭遇了 {enemy['name']}！")
    print(f"敌人等级：{enemy['level']}级  |  生命值：{enemy['hp']}  |  攻击力：{enemy['attack']}")
    input("\n按回车开始战斗...")
    
    enemy_hp = enemy['hp']
    player_hp = player.hp
    
    while True:
        render_ui(player, f"【战斗中】{enemy['name']} 剩余血量：{enemy_hp} | 你的血量：{player_hp}")
        print("\n请选择行动：")
        print("1. 普通攻击")
        print("2. 使用技能")
        print("3. 使用道具")
        print("4. 逃跑")
        
        choice = input("请输入选项编号：")
        
        if choice == "1":
            damage = player.attributes['力量'] * 2
            enemy_hp -= damage
            print(f"\n你发动普通攻击，对{enemy['name']}造成了{damage}点伤害！")
            if enemy_hp <= 0:
                exp = enemy['level'] * 100
                msg = player.add_exp(exp)
                input(f"\n你战胜了{enemy['name']}！{msg[1]}按回车继续...")
                logger.info(f"战斗胜利，击败{enemy['name']}")
                return True
        elif choice == "2":
            if not player.skills:
                print("\n你还没有学会任何技能！")
                input("按回车继续...")
                continue
            print("\n请选择技能：")
            active_skills = [s for s in player.skills if s.type == "主动"]
            if not active_skills:
                print("\n你没有可用的主动技能！")
                input("按回车继续...")
                continue
            for i, skill in enumerate(active_skills, 1):
                print(f"[{i}] {skill.name} (消耗：{skill.effect.get('消耗', 0)}MP)")
            skill_choice = input("请输入技能编号：")
            if skill_choice.isdigit() and 1 <= int(skill_choice) <= len(active_skills):
                skill = active_skills[int(skill_choice)-1]
                success, msg = skill.use(player)
                if success:
                    damage = skill.effect.get('伤害', '100%智力')
                    if isinstance(damage, str) and '%' in damage:
                        attr = damage.split('%')[1]
                        percent = float(damage.split('%')[0]) / 100
                        damage = int(player.attributes.get(attr, 10) * percent)
                    enemy_hp -= int(damage)
                    print(f"\n{msg}，对{enemy['name']}造成了{damage}点伤害！")
                    if enemy_hp <= 0:
                        exp = enemy['level'] * 100
                        msg = player.add_exp(exp)
                        input(f"\n你战胜了{enemy['name']}！{msg[1]}按回车继续...")
                        logger.info(f"战斗胜利，击败{enemy['name']}")
                        return True
                else:
                    print(f"\n{msg}")
                    input("按回车继续...")
                    continue
            else:
                print("\n无效的技能编号！")
                input("按回车继续...")
                continue
        elif choice == "3":
            # 道具系统待实现
            print("\n道具系统开发中...")
            input("按回车继续...")
            continue
        elif choice == "4":
            if player.attributes['敏捷'] > enemy.get('agility', 10):
                input("\n你成功逃跑了！按回车继续...")
                logger.info(f"战斗逃跑，逃离{enemy['name']}")
                return False
            else:
                print("\n逃跑失败！")
        else:
            print("\n无效的选项！")
            input("按回车继续...")
            continue
        
        # 敌人回合
        print(f"\n{enemy['name']}发动攻击！")
        damage = enemy['attack'] - player.attributes['体质'] // 2
        if damage < 1:
            damage = 1
        player_hp -= damage
        player.hp = player_hp
        print(f"你受到了{damage}点伤害！")
        
        if player_hp <= 0:
            logger.info(f"战斗失败，被{enemy['name']}击败")
            player.ending = "death"
            input("\n你战败了！游戏结束...按回车返回主菜单...")
            return None
        
        input("按回车继续下一回合...")
