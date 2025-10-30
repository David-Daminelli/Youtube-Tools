from googleapiclient.discovery import build
from .yt_common import get_yt_id, iso8601_duration_to_seconds
import pandas as pd

class Scraper:
  def __init__(self, api_key: str, version = "v3"):
    """Initiate class using given API key"""
    self.api_key = api_key
    self.youtube = build("youtube", version, developerKey=self.api_key)

  def get_comments(self, id = None, link = None) -> pd.DataFrame:
    """Returns a DataFrame with all comments from a YouTube video"""
    comments = pd.DataFrame(columns=["author",
                                     "pub_date",
                                     "update_date",
                                     "likes",
                                     "replys",
                                     "original",
                                     "display"])

    if id is not None:
      video_id = id
    elif link is not None:
      video_id = get_yt_id(link)
    else:
      raise ValueError('No ID or link were parsed.')

    next_page_token = None
    while True:
      request = self.youtube.commentThreads().list(
              part="snippet",
              videoId=video_id,
              maxResults=100,
              pageToken=next_page_token,
              textFormat="plainText"
          )
      resp = request.execute()

      for item in resp['items']:
        topcomment = item['snippet']['topLevelComment']['snippet']
        new_row = {
          "author"      : topcomment["authorDisplayName"],
          "pub_date"    : topcomment["publishedAt"] ,
          "update_date" : topcomment["updatedAt"] ,
          "likes"       : topcomment["likeCount"] ,
          "replys"      : item['snippet']['totalReplyCount'],
          "original"    : topcomment["textOriginal"] ,
          "display"     : topcomment["textDisplay"]
          }
        comments = pd.concat([comments, pd.DataFrame([new_row])], ignore_index=True)

      next_page_token = resp.get('nextPageToken')

      if not next_page_token:
        break

    return comments

  def get_playlist(self, id = None, link = None):
    if id is not None:
      pl_id = id
    elif link is not None:
      pl_id = get_yt_id(link)
    else:
      raise ValueError('No ID or link were parsed.')

    playlist_ids = pd.DataFrame(columns = ["title", "id", "published"])
    next_page_token = None

    while True:
        request = self.youtube.playlistItems().list(
            part="snippet,contentDetails",
            playlistId = get_yt_id(pl_id),
            maxResults = 50,
            pageToken=next_page_token
        )

        resp = request.execute()
        for item in resp["items"]:
            new_row = {
                "title": item['snippet']['title'],
                "id": item['contentDetails']['videoId'],
                "published": item['contentDetails'].get('videoPublishedAt', None)
            }
            playlist_ids = pd.concat([playlist_ids, pd.DataFrame([new_row])],
                                    ignore_index=True)

        next_page_token = resp.get('nextPageToken')
        if not next_page_token:
            break

    return playlist_ids

  def get_duration(self, id_list):
    video_data = pd.DataFrame(columns = ["title", "id", "duration_iso8601"])
    for i in range(0, len(id_list), 50):
        chunk = list(id_list[i:i+50])

        request = self.youtube.videos().list(
            part='snippet,contentDetails',
            id=','.join(chunk)
        )

        resp = request.execute()

        for item in resp["items"]:
            new_row = {
                "title": item['snippet']['title'],
                "id": item['id'],
                "duration_iso8601": item['contentDetails']['duration']
            }
            video_data = pd.concat([video_data, pd.DataFrame([new_row])], ignore_index=True)
    video_data['duration_sec'] = video_data['duration_iso8601'].apply(iso8601_duration_to_seconds)
    return video_data

def get_yt_comment(api_key: str, video_id: str) -> pd.DataFrame:
  SC = Scraper(api_key)
  return SC.get_comments(video_id)