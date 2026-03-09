import requests
from algoliasearch.search.client import SearchClientSync


# Fetch sample dataset
url = "https://dashboard.algolia.com/api/1/sample_datasets?type=movie"

response = requests.get(url)


# Connect and authenticate with your Algolia app
_client = SearchClientSync("SOWI09KXCL", "e96a0a8b1c3faa27be259fcfc94b20f6")


# Debug print
print("Status Code:", response.status_code)
print("Response Text:", response.text[:300])  # Print first 300 characters of response

try:
    data = response.json()

    # Save records in Algolia index
    _client.save_objects(
        index_name="movies_index",
        objects=data,
    )
    print("Parsed JSON:", data)
except requests.exceptions.JSONDecodeError as e:
    print("JSON Decode Error:", e)

