from sklearn.neighbors import NearestNeighbors
import pandas as pd 
import numpy as np

def calculateScore(df, user_sliders, top_n):

    def score_song(row):
        return sum(1 - abs(row[feature] - value) for feature, value in user_sliders.items())
    
    df['score'] = df.apply(score_song, axis=1)
    top_songs = df.sort_value("score", ascending=False).head(top_n)
    return top_songs

def knn_recommend(df, user_sliders, top_n=50):
    knn = NearestNeighbors(n_neighbors=top_n, metric='euclidean')

    features = list(user_sliders.keys())
    X = df[features].values
    print(X)

    knn.fit(X)

    user_vector = np.array([user_sliders[feature] for feature in features]).reshape(1, -1)
    distances, indices = knn.kneighbors(user_vector)

    top_tracks = df.iloc[indices[0]]
    return top_tracks