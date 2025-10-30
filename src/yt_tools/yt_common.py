import re

PATTERN = r"((?<=(v|V)/)|(?<=(\?|\&)v=)|(?<=be/)|(?<=embed/))([\w-]+)|(?<=list=)([\w-]+)"

def get_yt_id(url: str) -> str:
  """Return video or playlist id"""
  try:
    match = re.search(PATTERN, url).group()
  except Exception as e:
    print(f"Unable to get ID from url: {url}")
    print(f"Check if given url is correct or if the regex pattern need to be updated")
    raise Exception(e)

  if match == "watch":
    match = url.split("watch?v=")[-1].split("&")[0]

  return match

def iso8601_duration_to_seconds(duration):
    try:
      pattern = re.compile(r'PT(?:(\d+)H)?(?:(\d+)M)?(?:(\d+)S)?')
      m = pattern.match(duration)
      if not m:
          return 0
      hours = int(m.group(1) or 0)
      mins = int(m.group(2) or 0)
      secs = int(m.group(3) or 0)
      return hours * 3600 + mins * 60 + secs
    except:
      return None