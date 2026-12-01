# astrbot_plugin_cloudmusic

AstrBot 的网易云音乐插件：搜索、热评，还能被模型当工具调用。

> 基于 [AstrBot-Devs/astrbot_plugin_cloudmusic](https://github.com/AstrBot-Devs/astrbot_plugin_cloudmusic)（作者 mika），
> 原版依赖的两个公共 API 镜像已失效，这里改成了直连网易云官方 web 接口。

## 用法

| 用法 | 效果 |
|---|---|
| `/songp 海阔天空` | 卡片：封面 + 歌名 + 3 条热评（渲染服务不可用时自动退回文字卡片） |
| `/song 海阔天空` | 前 3 条搜索结果（歌名/ID/歌手/专辑/链接） |
| 直接说话「搜一下 XX 这首歌」 | 模型调 `netease_search` 工具 |

## 相比原版的改动

1. **接口**：原版用 `netease-music.api.harisfox.com` 和 `neteasecloudmusicapi.vercel.app`，
   实测一个 DNS 解析不了、一个超时。改为直连 `music.163.com` 的 web 接口：
   - 搜索 `/api/search/get/web`
   - 详情 `/api/song/detail`
   - 评论 `/api/v1/resource/comments/R_SO_4_{id}`
2. **工具改名**：原版的 LLM 工具叫 `search_music`，会和翻唱插件 `astrbot_plugin_matsuko_cover` 撞名，
   改成 `netease_search`。
3. **渲染兜底**：`html_render` 失败时退回文字卡片，不再直接报错。
4. 补了 `metadata.yaml`。

## 安装

```bash
cd AstrBot/data/plugins
git clone https://github.com/lingchenyinmeng/astrbot_plugin_cloudmusic.git
```

## 注意

走的是网易云公开接口，被限流时会搜索失败；需要更稳的话可以自己搭一个
[NeteaseCloudMusicApi](https://github.com/Binaryify/NeteaseCloudMusicApi) 再把地址填进 `api.py`。
