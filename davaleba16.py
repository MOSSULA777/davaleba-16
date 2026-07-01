

import requests
from concurrent.futures import ThreadPoolExecutor, ProcessPoolExecutor

API_URL = "https://jsonplaceholder.typicode.com/posts"
USER_IDS = [1, 2, 3, 4, 5]
REQUEST_TIMEOUT = 5  



# ნაბიჯი 1

def fetch_posts(user_id):
    """ერთი მომხმარებლის პოსტების ჩამოტვირთვა. თუ timeout-ი გადააჭარბა, აბრუნებს ცარიელ სიას."""
    try:
        response = requests.get(
            API_URL, params={"userId": user_id}, timeout=REQUEST_TIMEOUT
        )
        response.raise_for_status()
        return response.json()
    except requests.RequestException as exc:
        print(f"⚠️  User {user_id}-ის ჩამოტვირთვა ვერ მოხერხდა: {exc}")
        return []


def download_all_posts(user_ids):
    """ყველა მომხმარებლის პოსტების ერთდროული ჩამოტვირთვა ThreadPoolExecutor-ით."""
    all_posts = []
    with ThreadPoolExecutor(max_workers=5) as executor:
        results = list(executor.map(fetch_posts, user_ids))
    for posts in results:
        all_posts.extend(posts)
    return all_posts



# ნაბიჯი 2

def count_posts(all_posts):
    """თითოეული მომხმარებლის პოსტების რაოდენობა."""
    counts = {}
    for post in all_posts:
        user_id = post["userId"]
        counts[user_id] = counts.get(user_id, 0) + 1
    return counts


def find_longest_post(all_posts):
    """ყველაზე გრძელი body-ს მქონე პოსტი."""
    if not all_posts:
        return None
    return max(all_posts, key=lambda p: len(p["body"]))


def average_title_length(all_posts):
    """სათაურების საშუალო სიგრძე სიმბოლოებში."""
    if not all_posts:
        return 0.0
    total_length = sum(len(post["title"]) for post in all_posts)
    return total_length / len(all_posts)



# ნაბიჯი 3

def print_results(counts, longest_post, avg_title_len):
    width = 40
    print("=" * width)
    print("        პოსტების ანალიზი".center(width))
    print("=" * width)
    print(f"{'მომხმარებელი':<15}{'პოსტების რაოდენობა':>20}")
    print("-" * width)
    for user_id in sorted(counts.keys()):
        print(f"User {user_id:<10}{counts[user_id]:>20}")
    print()

    print("ყველაზე გრძელი პოსტი:")
    if longest_post:
        title = longest_post["title"]
        title_preview = title if len(title) <= 40 else title[:40] + "..."
        print(f"  მომხმარებელი: User {longest_post['userId']}")
        print(f'  სათაური: "{title_preview}"')
        print(f"  სიგრძე: {len(longest_post['body'])} სიმბოლო")
    else:
        print("  მონაცემები არ მოიძებნა.")
    print()

    print(f"სათაურების საშუალო სიგრძე: {avg_title_len:.1f} სიმბოლო")
    print("=" * width)


def main():
    print("პოსტების ჩამოტვირთვა (Threads)...")
    all_posts = download_all_posts(USER_IDS)
    print(f"სულ ჩამოტვირთულია {len(all_posts)} პოსტი.\n")

    print("ანალიზის გაშვება (Processes)...")
    with ProcessPoolExecutor() as executor:
        f_count = executor.submit(count_posts, all_posts)
        f_longest = executor.submit(find_longest_post, all_posts)
        f_avg = executor.submit(average_title_length, all_posts)

        counts = f_count.result()
        longest_post = f_longest.result()
        avg_title_len = f_avg.result()

    print()
    print_results(counts, longest_post, avg_title_len)


if __name__ == "__main__":
    main()