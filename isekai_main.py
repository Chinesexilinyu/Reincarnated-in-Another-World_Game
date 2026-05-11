#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""异世界转生游戏主入口"""
import os
from isekai_models import Player, StoryNode, Skill
from isekai_systems import render_ui, show_player_status, save_game, load_game, get_save_list, battle
from isekai_config import *

# 初始化全局剧情节点
STORY_NODES = {}

def start_on_enter(player):
    """进入开始节点"""
    if not player.name:
        render_ui(player, "【游戏开始】\n\n你死了。\n\n在一次意外事故中，你的生命走到了尽头。但当你再次睁开眼睛时，发现自己来到了一个完全陌生的世界...")
        player.name = input("\n请输入你的名字：")
        
        # 初始属性点分配
        render_ui(player, "【属性分配】\n\n作为转生者，你获得了20点额外属性点，请分配到6项基础属性：")
        points = 20
        while points > 0:
            print(f"\n剩余属性点：{points}")
            for i, attr in enumerate(BASE_ATTRIBUTES, 1):
                print(f"{i}. {attr}: {player.attributes[attr]}")
            
            choice = input("\n请选择要增加的属性编号：")
            if choice.isdigit() and 1 <= int(choice) <= len(BASE_ATTRIBUTES):
                attr = BASE_ATTRIBUTES[int(choice)-1]
                add = input(f"要增加多少点{attr}？")
                if add.isdigit() and 1 <= int(add) <= points:
                    add = int(add)
                    player.attributes[attr] += add
                    points -= add
                    print(f"成功增加{add}点{attr}！")
                else:
                    print("无效的数值！")
            else:
                print("无效的选项！")
        
        # 初始赠送转生者特权技能
        for skill_data in SKILL_TREES["隐藏系"]["skills"]:
            if skill_data["id"] == "s502":
                player.skills.append(Skill(skill_data))
                break

def init_story():
    """初始化剧情节点"""
    global STORY_NODES
    
    STORY_NODES["start"] = StoryNode(
        node_id="start",
        title="转生",
        content="""你死了。

在一次加班回家的路上，为了救一个横穿马路的小女孩，你被卡车撞飞，失去了意识。

当你再次睁开眼睛时，发现自己躺在一个陌生的木屋里，周围的一切都充满了中世纪的风格。
你摸了摸自己的身体，竟然变成了一个15岁左右的少年！

"你醒啦？"一个清脆的声音传来，一个穿着朴素的少女端着一碗粥走了进来，"我叫艾米丽，是村里的医生，你在森林里晕倒了，是猎人把你救回来的。"

你这才意识到，你转生到了一个异世界...""",
        on_enter=start_on_enter,
        choices=[
            {"text": "询问少女这是哪里", "next": "village_intro", "effect": lambda p: p.change_relationship("艾米丽", 10)},
            {"text": "查看自己的身体状态", "action": "show_status"},
            {"text": "立刻离开村子去冒险", "next": "leave_village"}
        ]
    )
    
    STORY_NODES["village_intro"] = StoryNode(
        node_id="village_intro",
        title="新手村",
        content="""艾米丽笑了笑："这里是风车村，位于神圣帝国的边境，最近魔物出没很频繁，你一个人在森林里太危险了。"

"对了，你叫什么名字？看你的穿着不像是本地人。"
你告诉了她你的名字，并谎称自己失忆了，不记得以前的事情。

"原来是这样，真可怜。"艾米丽露出了同情的表情，"那你先在村里养好伤再说吧，村长是个好人，一定会收留你的。"

这时，一个身材魁梧的中年男人走了进来："听说你醒了？我是这个村子的村长，你可以暂时住在村里，不过最近村子遭到了哥布林的袭击，如果你能帮忙的话，我们会给你报酬。"
""",
        choices=[
            {"text": "答应村长的请求，帮忙对付哥布林", "next": "goblin_quest", "effect": lambda p: p.add_exp(50)},
            {"text": "拒绝村长，直接去城里", "next": "go_to_city", "effect": lambda p: p.change_relationship("艾米丽", -10)},
            {"text": "先在村子里转转，了解一下情况", "next": "explore_village"}
        ]
    )
    
    STORY_NODES["goblin_quest"] = StoryNode(
        node_id="goblin_quest",
        title="哥布林讨伐任务",
        content="""村长很高兴："太好了！最近村子西边的矿洞被一群哥布林占领了，已经有好几个村民受伤了。你只要消灭10只哥布林，我就给你5个金币和一把铁剑作为奖励。"

你接受了任务，来到了矿洞门口，里面传来了哥布林的怪叫声...""",
        choices=[
            {"text": "冲进矿洞战斗", "next": "fight_goblin"},
            {"text": "先在周围观察一下", "next": "observe_goblin"}
        ]
    )
    
    STORY_NODES["fight_goblin"] = StoryNode(
        node_id="fight_goblin",
        title="对战哥布林",
        content="""你刚走进矿洞，就遇到了一只落单的哥布林！""",
        on_enter=lambda p: battle(p, {"name": "哥布林", "level": 2, "hp": 50, "attack": 10, "agility": 8}),
        choices=[
            {"text": "继续深入矿洞", "next": "goblin_cave_depth"},
            {"text": "返回村子交任务", "next": "village_reward"}
        ]
    )
    
    STORY_NODES["leave_village"] = StoryNode(
        node_id="leave_village",
        title="离开村子",
        content="""你不顾艾米丽的劝阻，坚持要离开村子。

刚走出村子不远，你就遇到了一群野狼！""",
        on_enter=lambda p: battle(p, {"name": "野狼", "level": 3, "hp": 80, "attack": 15, "agility": 12}),
        choices=[
            {"text": "继续前往城市", "next": "go_to_city"},
            {"text": "返回村子休养", "next": "village_intro"}
        ]
    )
    
    # 三大主线分支
    STORY_NODES["go_to_city"] = StoryNode(
        node_id="go_to_city",
        title="圣都",
        content="""经过几天的跋涉，你终于来到了神圣帝国的首都圣都。

城门处人来人往，你看到三个方向：
1. 骑士团正在招募新兵
2. 魔法学院正在招生
3. 冒险者公会在招收新人
""",
        choices=[
            {"text": "加入骑士团，成为神圣战士", "next": "knight_path", "condition": lambda p: p.attributes["力量"] >= 15},
            {"text": "报考魔法学院，学习魔法", "next": "mage_path", "condition": lambda p: p.attributes["智力"] >= 15},
            {"text": "加入冒险者公会，成为自由冒险者", "next": "adventurer_path"}
        ]
    )
    
    return STORY_NODES

def main_menu():
    """主菜单"""
    os.system('cls' if os.name == 'nt' else 'clear')
    print("="*80)
    print(" "*30 + "异世界转生 · 文字冒险")
    print("="*80)
    print("\n1. 开始新游戏")
    print("2. 读取存档")
    print("3. 游戏设置")
    print("4. 退出游戏")
    print("\n" + "="*80)
    
    while True:
        choice = input("请输入选项编号：")
        if choice == "1":
            return "new"
        elif choice == "2":
            return "load"
        elif choice == "3":
            return "settings"
        elif choice == "4":
            return "exit"
        else:
            print("无效的选项，请重新输入！")

def load_menu():
    """读取存档菜单"""
    os.system('cls' if os.name == 'nt' else 'clear')
    print("="*80)
    print(" "*35 + "读取存档")
    print("="*80)
    
    saves = get_save_list()
    for slot, mtime, save_type in saves:
        time_str = time.strftime("%Y-%m-%d %H:%M:%S", time.localtime(mtime))
        if slot == 0:
            print(f"0. 自动存档 - {time_str}")
        else:
            print(f"{slot}. 存档位 {slot} - {time_str}")
    
    print("\n0. 返回主菜单（如无自动存档则输入任意数字返回）")
    print("\n" + "="*80)
    
    while True:
        choice = input("请选择存档位：")
        if choice == "0":
            return None
        if choice.isdigit():
            slot = int(choice)
            player, msg = load_game(slot, auto=(slot==0))
            if player:
                print(msg)
                input("按回车开始游戏...")
                return player
            else:
                print(msg)
                input("按回车继续...")
        else:
            print("无效的选项，请重新输入！")

def game_loop(player, story_nodes):
    """游戏主循环"""
    while True:
        if player.ending:
            # 游戏结束，显示结局
            render_ui(player, f"【游戏结束】\n\n{ENDINGS.get(player.ending, '未知结局')}")
            input("按回车返回主菜单...")
            return
        
        current_node = story_nodes.get(player.current_node)
        if not current_node:
            render_ui(player, "剧情节点不存在，游戏结束...")
            input("按回车返回主菜单...")
            return
        
        content = current_node.enter(player)
        render_ui(player, f"【{current_node.title}】\n\n{content}")
        
        choices = current_node.get_available_choices(player)
        
        print("\n请选择：")
        for i, choice in enumerate(choices, 1):
            print(f"{i}. {choice['text']}")
        
        base_count = len(choices) + 1
        print(f"{base_count}. 查看角色属性")
        print(f"{base_count + 1}. 手动保存游戏")
        print(f"{base_count + 2}. 切换自动存档（当前：{'开启' if player.auto_save else '关闭'}）")
        print(f"{base_count + 3}. 返回主菜单")
        
        choice = input("\n请输入选项编号：")
        
        if choice == str(base_count):
            show_player_status(player)
            continue
        elif choice == str(base_count + 1):
            while True:
                slot = input("请输入存档位(1-10)：")
                if slot.isdigit() and 1 <= int(slot) <= 10:
                    success, msg = save_game(player, int(slot))
                    print(msg)
                    input("按回车继续...")
                    break
                else:
                    print("无效的存档位，请重新输入！")
            continue
        elif choice == str(base_count + 2):
            player.auto_save = not player.auto_save
            print(f"自动存档已{'开启' if player.auto_save else '关闭'}")
            input("按回车继续...")
            continue
        elif choice == str(base_count + 3):
            confirm = input("确定要返回主菜单吗？(y/n)：")
            if confirm.lower() == 'y':
                return
            continue
        
        if choice.isdigit() and 1 <= int(choice) <= len(choices):
            selected = choices[int(choice)-1]
            player.choices_made.append(selected.get("text", ""))
            
            if "effect" in selected and callable(selected["effect"]):
                selected["effect"](player)
            
            if "action" in selected:
                if selected["action"] == "show_status":
                    show_player_status(player)
                continue
            
            if "next" in selected:
                player.current_node = selected["next"]
                continue
        else:
            print("无效的选项，请重新输入！")
            input("按回车继续...")

def main():
    """主函数"""
    import time
    story_nodes = init_story()
    
    while True:
        menu_choice = main_menu()
        
        if menu_choice == "exit":
            print("感谢游玩！")
            break
        elif menu_choice == "new":
            player = Player()
            game_loop(player, story_nodes)
        elif menu_choice == "load":
            player = load_menu()
            if player:
                game_loop(player, story_nodes)
        elif menu_choice == "settings":
            print("设置功能开发中...")
            input("按回车返回主菜单...")

if __name__ == "__main__":
    main()
