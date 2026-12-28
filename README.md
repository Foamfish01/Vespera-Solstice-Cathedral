# 灼夏冥庭 · Vespera

夏至日食下的黑石大教堂、赤翼和倒悬环廊。Minecraft Java 26.2 创造模式地图。

**[下载独立存档 ZIP](https://github.com/Foamfish01/Vespera-Solstice-Cathedral/raw/refs/heads/main/Vespera-Java-26.2.zip)**　·　[高清全景](gallery/hero.jpg)　·　[更多视角](gallery)　·　[Foamfish-sky-Realms](https://github.com/topics/foamfish-sky-realms)

![灼夏冥庭全景](gallery/hero.jpg)

## 游览路线

从日晷中央起步，沿红色长阶往北。两侧的尖塔逐级抬高，走到玫瑰窗下面能看见双角之间的日食。进入教堂看肋拱、长窗和成排高座，再向外飞到翼膜下，沿发光的斜环绕到建筑背面。

回到长阶下方，向下看三道收窄的浮环。断口随高度错开，长肋从外廊斜穿而下，弯向中央的倒悬晶核。深色部分以黑石、下界砖和黑曜石为主。熔岩纹、橙红玻璃和菌光体组成日冕与翼膜的高光。

| 近看入口 | 日蚀祭坛与长窗 |
| --- | --- |
| ![入口](gallery/portal.jpg) | ![日蚀祭坛与长窗](gallery/interior.jpg) |

![从外环下方看倒悬拱廊](gallery/crypt.jpg)

![侧上方俯瞰赤翼与日冕](gallery/day.jpg)

## 安装与游览

1. 从上方链接下载 `Vespera-Java-26.2.zip`，解压出 `Vespera` 文件夹。仓库源码压缩包里另有这份 ZIP。
2. 将解压的世界目录放进所选 Java 实例的 saves，确保位置为 `saves/Vespera/level.dat`。已有同名世界时请先给新目录改名。
3. 在 Java 26.2 单人游戏里选择「灼夏冥庭」。首次进入时建议先用中等视距载入，等光照和区块加载后再根据设备调高。建筑宽度超过一千格，常规视距下建议分段飞行欣赏。

保留世界内置的 **VesperaSky** 增高数据包。主世界高 1152 格，范围从 Y = −64 到 Y = 1087。若客户端提示禁用数据包或以安全模式打开，先退出检查版本和文件，避免高处的建筑丢失。无需另装建筑模组。

| 位置 | 指令 |
| --- | --- |
| 出生平台 | `/tp @s 0.5 257 355.5 180 -26` |
| 主殿前段 | `/tp @s 0.5 353 -20.5 180 -16` |
| 夜间灯光 | `/time set midnight` |

## 建造和检查

- 宽、深、高分别为 **1,127 × 794 × 1,095 格**。海面上方有 14,663,167 个非空气方块，含 604,809 个玻璃方块和 11,864 支末地烛。完整清单见 [stats.json](src/stats.json)。
- 离线读回 5,184 个区块，对比方块、地表高度图、出生平台和主路。ZIP 已解压校验。没有在实际的 Fabric 0.19.5 客户端中加载测试。高处构件和部分外廊供创造飞行游览，未逐层验证所有内部动线。
- 图集取自存档读回的真实方块布局。材质、天空、云海、玻璃、光晕和部分非完整方块由离线程序近似模拟，游戏显示取决于光影、视距和资源包。
- ZIP 的 SHA-256 为 `872f65e11a86927825d0a632262d9f612576b7672a2744ce7907800fbc3223a3`。

## 从源码生成

建议在单独的干净副本里运行，生成过程会写入同名世界、图集和 ZIP。使用 Python 3.12、NumPy、Pillow 与支持 OpenMP 的 g++。请为体素缓存与临时图像预留约 4 GB 磁盘空间。

```powershell
Set-Location -LiteralPath .\src
python -B city.py
python -B save.py
python -B verify.py
python -B render.py
```

## Foamfish-sky-Realms

[曙光天阙](https://github.com/Foamfish01/Aurelia-Sky-City) · [灼夏冥庭](https://github.com/Foamfish01/Vespera-Solstice-Cathedral) · [月汐弦宫](https://github.com/Foamfish01/Selene-Moon-Harp) · [万花栖庭](https://github.com/Foamfish01/Hanami-Blossom-Court)
