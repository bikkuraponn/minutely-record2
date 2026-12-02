from googleapiclient.discovery import build


def get_video_stats(api_key, video_id):
    youtube = build('youtube', 'v3', developerKey=api_key)
    video_response = youtube.videos().list(
        part='statistics',
        id=video_id
    ).execute()
    items = video_response.get('items') or []
    if not items:
        raise RuntimeError(
            f"videos.list returned no items for video_id={video_id!r} "
            "(video deleted/private, or a transient API glitch)"
        )
    stats = items[0]['statistics']
    return {
        'comment_count': int(stats.get('commentCount', 0)),
        'view_count': int(stats.get('viewCount', 0)),
        'like_count': int(stats.get('likeCount', 0))
    }


def get_video_stats_for_ids(api_key, video_ids):
    """指定した動画群の統計を合計する。動画ID一式を1 API呼び出しで取得する。"""
    video_ids = [video_id.strip() for video_id in video_ids if video_id.strip()]
    if not video_ids:
        raise ValueError("video_ids must contain at least one video ID")

    youtube = build('youtube', 'v3', developerKey=api_key)
    video_response = youtube.videos().list(
        part='statistics',
        id=','.join(video_ids)
    ).execute()
    items = video_response.get('items') or []
    if not items:
        raise RuntimeError(
            f"videos.list returned no items for video_ids={video_ids!r} "
            "(all videos may be deleted/private, or this may be a transient API glitch)"
        )

    totals = {
        'total_comments': 0,
        'total_views': 0,
        'total_likes': 0,
    }
    for item in items:
        stats = item['statistics']
        totals['total_comments'] += int(stats.get('commentCount', 0))
        totals['total_views'] += int(stats.get('viewCount', 0))
        totals['total_likes'] += int(stats.get('likeCount', 0))
    return totals
