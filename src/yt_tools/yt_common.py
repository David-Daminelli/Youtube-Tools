import re

PATTERN = r"((?<=(v|V)/)|(?<=(\?|\&)v=)|(?<=be/)|(?<=embed/))([\w-]+)"

def get_yt_id(url: str) -> str:
  """Return video id"""
  try:
    match = re.search(PATTERN, url).group()
  except Exception as e:
    print(f"Unable to get ID from url: {url}")
    print(f"Check if given url is correct or if the regex pattern need to be updated")
    raise Exception(e)

  if match == "watch":
    match = url.split("watch?v=")[-1].split("&")[0]

  return match