# 勇者协会

老派西幻像素动作游戏的开场动画，约 88 秒。

**在线观看：<https://0use.net/HeroGuild/>**

百年前，八位勇者用生命封印了魔王，灵魂化作八块英灵石。一百年后封印破裂，其中一块落到了刚来登记的 F 级见习剑士面前。

## 操作

- 空格：播放 / 暂停
- 左右方向键：后退 / 前进 3 秒
- 进度条的六段对应六个镜头

## 目录

- `HeroGuild/index.html`：打包好的开场动画，单个文件，双击就能看
- `HeroGuild/src/`：源代码。`sets.py` 画场景，`cast.py` 画人物，`scenes.js` 编排镜头，`sound.js` 合成音乐和音效
- `NewAnimations/Townsfolk/`：为本项目绘制的镇民（老农、村姑、铁匠、商人）
- `.github/workflows/pages.yml`：推送到 `main` 后自动发布到 GitHub Pages

## 重新打包

需要 Python 3、Pillow、NumPy、Noto Serif CJK Bold 字体，以及下面的素材包（放在 `BaseAsset/`）。仓库里没有素材包和由它改出来的角色图，所以只克隆仓库无法重新打包，但可以直接观看成品。

```bash
python3 HeroGuild/src/build.py /tmp/heroguild
```

## 素材

部分角色使用并修改自 Zerie 的 [Tiny RPG Character Asset Pack](https://zerie.itch.io/tiny-rpg-character-asset-pack)。该素材包允许用于游戏项目，但禁止重新分发，修改后的也不行。请不要从本项目提取这些角色图另作他用，需要的话请到作者页面获取。
