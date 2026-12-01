"""网易云音乐 API（走官方 web 接口，不依赖第三方镜像）。

原版用的是 harisfox / vercel 的公共镜像，实测两个都挂了（一个 DNS 解析不了、
一个超时）。这里改成直连 music.163.com 的 web 接口，带 UA / Referer：
  搜索   /api/search/get/web?s=关键词&type=1&limit=N
  详情   /api/song/detail?ids=[歌曲ID]
  评论   /api/v1/resource/comments/R_SO_4_歌曲ID?limit=N
"""

from __future__ import annotations

from urllib.parse import quote

import aiohttp

BASE = "https://music.163.com"
_HEADERS = {
    "User-Agent": (
        "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
        "(KHTML, like Gecko) Chrome/120.0 Safari/537.36"
    ),
    "Referer": "https://music.163.com/",
    "Accept": "application/json, text/plain, */*",
}


class NeteaseCloudMusicAPI:
    def __init__(self):
        self.session = aiohttp.ClientSession(headers=_HEADERS)

    async def _get_json(self, path: str):
        try:
            timeout = aiohttp.ClientTimeout(total=15)
            async with self.session.get(BASE + path, timeout=timeout) as resp:
                if resp.status != 200:
                    return None
                return await resp.json(content_type=None)
        except Exception:
            return None

    async def fetch_song_detail(self, song_id):
        data = await self._get_json(f"/api/song/detail?ids=%5B{song_id}%5D")
        songs = (data or {}).get("songs") or []
        return songs[0] if songs else None

    async def fetch_song_data(self, keywords, limit=5, pic=True):
        kw = quote(str(keywords or ""))
        data = await self._get_json(
            f"/api/search/get/web?s={kw}&type=1&limit={int(limit)}"
        )
        songs = ((data or {}).get("result") or {}).get("songs") or []
        result = []
        for song in songs[: int(limit)]:
            album = song.get("album") or {}
            info = {
                "id": song.get("id"),
                "name": song.get("name") or "",
                "artists": [
                    str(a.get("name") or "") for a in (song.get("artists") or [])
                ],
                "album": album.get("name") or "",
                "album_img1v1Url": album.get("picUrl") or "",
            }
            if pic and not info["album_img1v1Url"]:
                detail = await self.fetch_song_detail(song.get("id"))
                if detail:
                    # 老接口给 album.picUrl，新接口给 al.picUrl，两个都认
                    info["album_img1v1Url"] = (
                        (detail.get("al") or {}).get("picUrl")
                        or (detail.get("album") or {}).get("picUrl")
                        or ""
                    )
            result.append(info)
        return result

    async def fetch_song_comments(self, song_id, limit=5):
        data = await self._get_json(
            f"/api/v1/resource/comments/R_SO_4_{song_id}?limit={int(limit)}"
        )
        rows = (data or {}).get("hotComments") or (data or {}).get("comments") or []
        out = []
        for c in rows[: int(limit)]:
            user = c.get("user") or {}
            out.append(
                {
                    "user_nickname": user.get("nickname") or "网易云用户",
                    "content": c.get("content") or "",
                    "likedCount": c.get("likedCount") or 0,
                }
            )
        return out

    async def close(self):
        await self.session.close()
