import json
import jmespath
from urllib.parse import urljoin
from db import insert_data

with open("coca_cola_instagram.json", "r", encoding="utf-8") as f:
    data = json.load(f)


profile = """

data.user.{  
  id : id,
  username : username, 
  full_name : full_name,
  biography : biography,
  followers : edge_followed_by.count,
  following : edge_follow.count,
  total_posts : edge_owner_to_timeline_media.count,
  profile_pic : profile_pic_url_hd
} 
"""

profile_data = jmespath.search(profile, data)

base_url = "https://www.instagram.com"

profile_data["profile_url"] = (
    urljoin(base_url, f"{profile_data['username']}/")
)


post_query = """
data.user.edge_owner_to_timeline_media.edges[].node.{
    shortcode: shortcode,
    is_video: is_video,
    views: video_view_count,
    likes: edge_liked_by.count,
    comments: edge_media_to_comment.count,
    image: display_url
}
"""

posts = jmespath.search(post_query, data)

post_base_url = "https://www.instagram.com/p/"

for post in posts:

    post["post_url"] = (
        urljoin(post_base_url, f"{post['shortcode']}/")
    )


related_query = """
data.user.edge_related_profiles.edges[].node.{
    full_name : full_name,
    username : username,
    is_private : is_private
}
"""

related_acc = jmespath.search(related_query, data)

finalobj = {
    "profile": profile_data,
    "posts": posts,
    "related_profile": related_acc
}

with open("coca_cola.json", "w", encoding="utf-8") as f:
    json.dump(finalobj, f, indent=4, ensure_ascii=False)

insert_data(finalobj)