# 勇者协会

老派西幻像素动作游戏，在浏览器里直接玩。

**[进入游戏主菜单](https://0use.net/HeroGuild/)**

[单独观看早期版本的开场动画](https://0use.net/HeroGuild/opening.html)

百年前，八位勇者用生命封印了魔王，灵魂化作八块英灵石。一百年后封印破裂，其中一块落到了刚来登记的 F 级见习剑士面前。

## 游戏操作

- WASD 走动和瞄准，空格跳，Shift 冲刺，E 交谈
- 法师是史诗英灵，可在协会训练场的兵器架试用。冒险时选择蓝色英灵门，清场后有机会在雕像处招募法师。用 `#dev/heroes/wizard/practice` 自由练习，或在 `#dev/heroes/wizard` 查看六种联动演示。按 1 放星核、按 2 闪现并留下幻影，两个技能可交换顺序。星核与幻影各持续 3 秒，按 3 会根据场上的组合召唤不同陨星。按住 J 可试穿核分裂和幻影协攻。空中按住 S 再按 J 可施放「星落回跃」，向下射出星弹并借力跃起，落地后可再用。星弹炸开时，场上的星核会额外震击一次，仍可接陨星。用 `#dev/heroes/wizard/plunge` 观看演示。
- 圣殿骑士是史诗英灵。进入蓝色英灵门，清场后有机会从雕像招募。也可以在训练场的兵器架直接试用，或在网址后加 `#dev/heroes/templar/practice` 与骷髅弓手练习。D + 空格跳上木台，S + 空格跳下。
- 按 1 举盾，最多 1.5 秒，收盾后冷却 1.2 秒。普攻只有第三击命中才获得一层圣光，命中多个敌人也只加一层。落盾击不加圣光。每次成功格挡获得一层圣光。举盾后 0.2 秒内完美格挡可免伤反击和反弹飞行物，同样只加一层。圣光只在头像上显示，最多三层。按 2 冲锋，起冲时消耗全部圣光，每层增加 6 点基础伤害，撞墙另加 4 点。按 3 施放裁决，落地时消耗全部圣光，每层增加 18 点基础伤害、14 点半径和 6 点削韧。
- 按住 W 斜上出招，在空中或平台上按住 S 斜下出招。弓箭手的箭、剑士的月牙剑气和士兵的掷剑都可以这样瞄准
- 首次打开直接进入主菜单。选择“开场动画”即可观看，播放时可按任意键跳过
- 在游戏首页网址后加 `#dev`（例如 `http://127.0.0.1:8765/#dev`）即可打开开发者后台，不影响存档。“打一场”可以选择已开放章节的关卡、首领或单个敌人，配好饰品、道具和状态再开打。“图鉴”可以逐个查看饰品、英灵、敌人、道具和过场的演示。`#dev/items` 直接打开饰品图鉴

## 开场动画页面的操作

- 空格：播放 / 暂停
- 左右方向键：后退 / 前进 3 秒
- 进度条的六段对应六个镜头

## 目录

- `HeroGuild/game.html`：打包好的游戏，单个文件，双击就能玩
- `HeroGuild/game/`：游戏源代码，用 Phaser 4 绘制。`art/` 画图，`systems/` 是玩法，`data/` 是数值和台词
- `HeroGuild/music/`：合成音乐和音效的程序
- `HeroGuild/index.html` 是本地游戏首页，打包时与 `game.html` 同步生成。直接访问根地址即可游玩。
- `HeroGuild/opening.html` 是打包好的早期开场动画，双击就能看
- `HeroGuild/src/`：源代码。`sets.py` 画场景，`cast.py` 画人物，`scenes.js` 编排镜头，`sound.js` 合成音乐和音效
- `NewAnimations/Townsfolk/`：为本项目绘制的镇民（老农、村姑、铁匠、商人）
- `.github/workflows/pages.yml`：推送到 `main` 后自动发布到 GitHub Pages

## 战斗数值与复测

新章节沿用第一章的[统一成长曲线和回复规则](HeroGuild/game/data/balance.json)。在 [敌人配置](HeroGuild/game/data/enemies.json) 设置单个敌人和招式，添加关卡时遵循[全章节战斗数值规则](HeroGuild/game/BALANCE.md)。运行 `node HeroGuild/game/tools/balance.test.js` 检查数值。

## 重新打包

需要 Python 3、Pillow、NumPy、Noto Serif CJK Bold 字体，以及下面的素材包（放在 `BaseAsset/`）。仓库里没有素材包和由它改出来的角色图，所以只克隆仓库无法重新打包，但可以直接观看成品。

```bash
python3 HeroGuild/game/build.py
```

```bash
python3 HeroGuild/src/build.py /tmp/heroguild
```

## 素材

部分角色使用并修改自 Zerie 的 [Tiny RPG Character Asset Pack](https://zerie.itch.io/tiny-rpg-character-asset-pack)。该素材包允许用于游戏项目，但禁止重新分发，修改后的也不行。请不要从本项目提取这些角色图另作他用，需要的话请到作者页面获取。
