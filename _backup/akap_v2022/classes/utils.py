import pickle


def load_pkl(path):
    with open(path, "rb") as f:
        PKL = pickle.load(f)
    return PKL


def save_pkl(path, obj):    
    with open(path, "wb") as f:
        pickle.dump(obj, f, pickle.HIGHEST_PROTOCOL)
    return