import mysql.connector

def insert_data(data):

    conn = mysql.connector.connect(
        host="localhost",
        user="root",
        password="actowiz",
        database="coca_cola"  # make sure DB name is correct
    )

    cursor = conn.cursor()

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS instagram_profile (
        id BIGINT PRIMARY KEY,
        username VARCHAR(255),
        full_name VARCHAR(255),
        biography TEXT,
        followers BIGINT,
        following BIGINT,
        total_posts BIGINT,
        profile_pic TEXT,
        profile_url TEXT
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS instagram_posts (
        id INT AUTO_INCREMENT PRIMARY KEY,
        pid BIGINT,
        shortcode VARCHAR(255),
        is_video BOOLEAN,
        views BIGINT,
        likes BIGINT,
        comments BIGINT,
        image TEXT,
        post_url TEXT,
        FOREIGN KEY (pid) REFERENCES instagram_profile(id) ON DELETE CASCADE
    )
    """)

    cursor.execute("""
    CREATE TABLE IF NOT EXISTS instagram_related_profiles (
        id INT AUTO_INCREMENT PRIMARY KEY,
        pid BIGINT,
        full_name VARCHAR(255),
        is_private BOOLEAN,
        username VARCHAR(255),
        FOREIGN KEY (pid) REFERENCES instagram_profile(id) ON DELETE CASCADE
    )
    """)

    profile = data.get("profile", {})
    profile_id = profile.get("id")  # Use JSON ID directly
    if not profile_id:
        raise ValueError("Profile ID is missing in JSON")
    profile_id = int(profile_id)

    cursor.execute("""
    INSERT INTO instagram_profile (
        id, username, full_name, biography, followers, following, total_posts, profile_pic, profile_url
    ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s,%s)
    ON DUPLICATE KEY UPDATE
        username=VALUES(username),
        full_name=VALUES(full_name),
        biography=VALUES(biography),
        followers=VALUES(followers),
        following=VALUES(following),
        total_posts=VALUES(total_posts),
        profile_pic=VALUES(profile_pic),
        profile_url=VALUES(profile_url)
    """, (
        profile_id,
        profile.get("username"),
        profile.get("full_name"),
        profile.get("biography"),
        profile.get("followers"),
        profile.get("following"),
        profile.get("total_posts"),
        profile.get("profile_pic"),
        profile.get("profile_url")
    ))

    posts_insert_query = """
    INSERT INTO instagram_posts (
        pid, shortcode, is_video, views, likes, comments, image, post_url
    ) VALUES (%s,%s,%s,%s,%s,%s,%s,%s)
    """
    for post in data.get("posts", []):
        cursor.execute(posts_insert_query, (
            profile_id,  # Use JSON profile ID
            post.get("shortcode"),
            post.get("is_video"),
            post.get("views"),
            post.get("likes"),
            post.get("comments"),
            post.get("image"),
            post.get("post_url")
        ))

 
    related_insert_query = """
    INSERT INTO instagram_related_profiles (
        pid, full_name, is_private, username
    ) VALUES (%s,%s,%s,%s)
    """
    for related in data.get("related_profile", []):
        cursor.execute(related_insert_query, (
            profile_id,  # Use JSON profile ID
            related.get("full_name"),
            related.get("is_private"),
            related.get("username")
        ))

    conn.commit()
    cursor.close()
    conn.close()

    print("Coca-Cola Instagram data inserted successfully!")