
import tweepy

# Use your Bearer Token from the Developer Portal

client = tweepy.Client(bearer_token=bearer_token)

# Example: Search for recent tweets
query = "AI"
tweets = client.search_recent_tweets(query=query, max_results=10)

for tweet in tweets.data:
    print(tweet.text)
