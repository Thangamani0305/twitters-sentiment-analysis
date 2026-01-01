import pytest
from SentimentAnalysis.sentiments import SentimentAnalysis
import sys
print(sys.path)

@pytest.fixture
def sa():
    """Fixture to create an instance of SentimentAnalysis."""
    return SentimentAnalysis()

def test_clean_tweet(sa):
    """Test the clean_tweet method."""
    tweet = "@user This is a test tweet! Check out https://example.com"
    cleaned = sa.clean_tweet(tweet)
    assert cleaned == "This is a test tweet Check out"

def test_calculate_percentage(sa):
    """Test the calculate_percentage method."""
    assert sa.calculate_percentage(50, 100) == 50.0
    assert sa.calculate_percentage(0, 100) == 0.0
    assert sa.calculate_percentage(25, 0) == 0  # Avoid division by zero

def test_analyze_sentiment(sa):
    """Test the analyze_sentiment method for all sentiment categories."""
    tweets = [
        {"text": "I love this!"},  # Strongly Positive
        {"text": "This is great!"},  # Positive
        {"text": "This is okay."},  # Neutral
        {"text": "This is not good."},  # Weakly Negative
        {"text": "This is bad."},  # Negative
        {"text": "This is terrible!"},  # Strongly Negative
        {"text": "This is fine."}  # neutral
    ]
    sentiment_data = sa.analyze_sentiment(tweets)

    assert sentiment_data["spositive"] == 1  # Strongly Positive
    assert sentiment_data["positive"] == 2 # Positive
    assert sentiment_data["neutral"] == 2 # Neutral
    assert sentiment_data["wnegative"] == 2 # Weakly Negative
    assert sentiment_data["negative"] == 1  # Negative
    assert sentiment_data["snegative"] == 1  # Strongly Negative
    assert sentiment_data["wpositive"] == 0  # Weakly Positive

def test_determine_overall_sentiment(sa):
    """Test the determine_overall_sentiment method."""
    assert sa.determine_overall_sentiment(0) == "Neutral"
    assert sa.determine_overall_sentiment(0.2) == "Weakly Positive"
    assert sa.determine_overall_sentiment(0.5) == "Positive"
    assert sa.determine_overall_sentiment(0.8) == "Strongly Positive"
    assert sa.determine_overall_sentiment(-0.2) == "Weakly Negative"
    assert sa.determine_overall_sentiment(-0.5) == "Negative"
    assert sa.determine_overall_sentiment(-0.8) == "Strongly Negative"

def test_plot_pie_chart(sa, tmp_path):
    """Test the plot_pie_chart method."""
    sentiment_data = {
        "positive": 10,
        "wpositive": 5,
        "spositive": 2,
        "neutral": 8,
        "negative": 7,
        "wnegative": 3,
        "snegative": 1
    }
    output_path = tmp_path / "sentiment_pie_chart.png"
    sa.plot_pie_chart(sentiment_data, str(output_path))

    # Verify the file was created
    assert output_path.exists()

def test_save_to_csv(sa, tmp_path):
    """Test the save_to_csv method."""
    tweets = ["This is a test tweet.", "Another test tweet."]
    file_path = tmp_path / "tweets.csv"
    sa.save_to_csv(tweets, str(file_path))

    # Verify the file was created
    assert file_path.exists()

    # Verify the content of the file
    with open(file_path, 'r', encoding='utf-8') as f:
        lines = f.readlines()
        assert lines[0].strip() == "Tweet"
        assert lines[1].strip() == "This is a test tweet."
        assert lines[2].strip() == "Another test tweet."
        
