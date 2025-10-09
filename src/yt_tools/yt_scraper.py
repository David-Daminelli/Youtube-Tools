from googleapiclient.discovery import build
import pandas as pd

class Scraper:
  def __init__(self, api_key: str, version = "v3"):
    """Initiate class using given API key"""
    self.api_key = api_key
    self.youtube = build("youtube", version, developerKey=self.api_key)

  def get_comments(self, video_id: str) -> pd.DataFrame:
    """Returns a DataFrame with all comments from a YouTube video"""
    comments = pd.DataFrame(columns=["author",
                                     "pub_date",
                                     "update_date",
                                     "likes",
                                     "replys",
                                     "original",
                                     "display"])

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

def get_yt_comment(api_key: str, video_id: str) -> pd.DataFrame:
  SC = Scraper(api_key)
  return SC.get_comments(video_id)