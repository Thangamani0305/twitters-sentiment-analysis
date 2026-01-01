import os
import numpy as np
import pandas as pd
import time
import warnings
warnings.simplefilter("ignore")

# Now import your other libraries
from textblob import TextBlob


import tweepy, csv, re
from textblob import TextBlob
import matplotlib
matplotlib.use('agg')
import matplotlib.pyplot as plt
from flask import Blueprint, render_template, request


second = Blueprint("second", __name__, static_folder="static", template_folder="templates")


@second.route("/sentiment_analyzer", methods=['GET', 'POST'])
def sentiment_analyzer():
    return render_template("sentiment_analyzer.html")


class SentimentAnalysis:

    def __init__(self):
        self.tweets = []
        self.tweetText = []
    def fetch_tweets(self,client,query,max_results):
        tweets = []
        next_token = None
        api_calls = 0  # Track the number of API calls
        while len(tweets) < max_results:
            try:
                response = client.search_recent_tweets(
                    query=query,
                    max_results=min(max_results - len(tweets), 100),
                    tweet_fields=["id", "text", "created_at"],
                    next_token=next_token
                )
                api_calls += 1  # Increment API call count
                print(f"API Call #{api_calls}: Fetched {len(response.data) if response.data else 0} tweets.")
                if response.data:
                    tweets.extend(response.data)
                    next_token = response.meta.get("next_token")
                    if not next_token:
                        break
                else:
                    print("No more tweets found.")
                    break
            except tweepy.errors.TooManyRequests:
                print("Rate limit reached.")
                #time.sleep(15)
        return tweets
            
            
         

    def DownloadData(self, keyword, tweets):

       
        #my email client id
        client = tweepy.Client([bearer_token])
       
        print(f"Client: {client} .")  # Debug: Check the number of tweets fetched
        
        # Convert tweets to an integer
        try:
            tweets = int(tweets)
        except ValueError:
            print("Invalid number of tweets. Please enter a valid integer.")
            return None


        #fetching tweets with rate limit handling 
        self.tweets=self.fetch_tweets(client,keyword,tweets)
        print(f"Fetched {len(self.tweets)} tweets. and key word id {keyword}")  # Debug: Check the number of tweets fetched
        tweets = int(tweets)  # Convert tweets to an integer
        # Debug: Check if tweets were fetched
        if not self.tweets:
           print("No tweets found or rate limit reached.")
           return None
        print(f"Number of tweets fetched: {len(self.tweets)}")
        

        # Open/create a file to append data to
        csvFile = open(r"C:\Users\sivas\OneDrive\Desktop\thangamani-git\SentimentAnalysis\result.csv", 'a',newline="",encoding='utf-8')

        # Use csv writer
        csvWriter = csv.writer(csvFile)
        print('Writing to CSV file...')
        # initialize variables to store info
        polarity = 0
        positive = 0
        wpositive = 0
        spositive = 0
        negative = 0
        wnegative = 0
        snegative = 0
        neutral = 0

        # iterating through tweets fetched
        for tweet in self.tweets:
            # Clean the tweet text
            self.tweetText.append(self.cleanTweet(tweet.text).encode('utf-8'))

            # perform sentiment analysis
            analysis = TextBlob(tweet.text)

            # catogorizing sentiments
            polarity += analysis.sentiment.polarity  # adding up polarities to find the average later
            if (analysis.sentiment.polarity == 0):  # adding reaction of how people are reacting to find average later
                neutral += 1
            elif (0 < analysis.sentiment.polarity <= 0.3):
                wpositive += 1
            elif (0.3 < analysis.sentiment.polarity <= 0.6):
                positive += 1
            elif (0.6 < analysis.sentiment.polarity <= 1):
                spositive += 1
            elif (-0.3 < analysis.sentiment.polarity <= 0):
                wnegative += 1
            elif (-0.6 < analysis.sentiment.polarity <= -0.3):
                negative += 1
            elif (-1 < analysis.sentiment.polarity <= -0.6):
                snegative += 1

        # Write to csv and close csv file
        csvWriter.writerow(self.tweetText)
        csvFile.close()

        # finding percentage of how people are reacting
        positive = self.percentage(positive, tweets)
        wpositive = self.percentage(wpositive, tweets)
        spositive = self.percentage(spositive, tweets)
        negative = self.percentage(negative, tweets)
        wnegative = self.percentage(wnegative, tweets)
        snegative = self.percentage(snegative, tweets)
        neutral = self.percentage(neutral, tweets)

        # finding average polarity
        polarity = polarity / tweets

        # printing out data
        #  print("How people are reacting on " + keyword + " by analyzing " + str(tweets) + " tweets.")
   
   
     #  print()
        #  print("General Report: ")
        #Determine overall sentiment based on polarity
        if (polarity == 0):
            htmlpolarity = "Neutral"

        # print("Neutral")
        elif ( 0 < polarity <= 0.3):
            htmlpolarity = "Weakly Positive"
            # print("Weakly Positive")
        elif (0.3 < polarity <= 0.6):
            htmlpolarity = "Positive"
        elif ( 0.6 < polarity <= 1):
            htmlpolarity = "Strongly Positive"
        elif (-0.3 < polarity <= 0):
            htmlpolarity = "Weakly Negative"
        elif (-0.6 < polarity <= -0.3):
            htmlpolarity = "Negative"
        elif (-1 < polarity <= -0.6):
            htmlpolarity = "strongly Negative"


        self.plotPieChart(positive, wpositive, spositive, negative, wnegative, snegative, neutral, keyword, tweets)
        print(polarity,htmlpolarity)
        return polarity,htmlpolarity,positive,wpositive, spositive,negative,wnegative, snegative,neutral,keyword,tweets

    def cleanTweet(self, tweet):
        # Remove Links, Special Characters etc from tweet
        return ' '.join(re.sub(r"(@[A-Za-z0-9]+)|([^0-9A-Za-z \t]) | (\\w +:\ / \ / \S +)", " ", tweet).split())

    # function to calculate percentage
    def percentage(self, part, whole):
        temp = 100 * float(part) / float(whole)
        return round(temp, 2)


    def plotPieChart(self, positive, wpositive, spositive, negative, wnegative, snegative, neutral, keyword, tweets):
        
       

        # Data for the pie chart
        labels = ['Positive', 'Weakly Positive', 'Strongly Positive', 'Neutral', 'Negative', 'Weakly Negative', 'Strongly Negative']
        sizes = [positive, wpositive, spositive, neutral, negative, wnegative, snegative]
        colors = ['yellowgreen', 'lightgreen', 'darkgreen', 'gold', 'red', 'lightsalmon', 'darkred']

        # Create the pie chart
        plt.figure(figsize=(10, 7))
        plt.pie(sizes, labels=labels, colors=colors, autopct='%1.1f%%', startangle=140)
        plt.axis('equal')  # Equal aspect ratio ensures the pie chart is circular.

        # Save the chart
        plot_path = "C:\\Users\\sivas\\OneDrive\\Desktop\\thangamani-git\\SentimentAnalysis\\SentimentAnalysis\\static\\images\\plot1.png"
        if os.path.exists(plot_path):
            os.remove(plot_path)  # Remove the old plot if it exists
        plt.savefig(plot_path)
        plt.close()


@second.route("/sentiment_logic", methods=['POST','GET'])
def sentiment_logic():
    keyword = request.form.get('keyword')
    tweets = request.form.get('tweets')
     # Convert tweets to an integer
    #try:
     #   tweets = int(tweets)
    #except ValueError:
      #  return "Invalid number of tweets. Please enter a valid integer.", 400
    sa = SentimentAnalysis()
    result = sa.DownloadData(keyword, tweets)
    if result:
      polarity, htmlpolarity, positive, wpositive, spositive, negative, wnegative, snegative, neutral, keyword1, tweet1=result
      return render_template('sentiment_analyzer.html', polarity=polarity, htmlpolarity=htmlpolarity, positive=positive, wpositive=wpositive, spositive=spositive,
                           negative=negative, wnegative=wnegative, snegative=snegative, neutral=neutral, keyword=keyword1, tweets=tweet1)
    else:
        return "no tweets found!",400

@second.route('/visualize', endpoint='visualize_chart')
def visualize():
    #return render_template('visualize.html', plot1=r"C:\Users\sivas\OneDrive\Desktop\thangamani-git\SentimentAnalysis\static\images\plot1.png)
    return render_template('visualize.html')