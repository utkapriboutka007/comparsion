import pandas as pd
from sentence_transformers import SentenceTransformer
import faiss
import os
import pickle


def save_embeddings(embeddings, file_path):
    """
    Сохранить эмбеддинги на диск
    :param embeddings: посчитанные эмбилдинги
    :param file_path: путь куда будем сохранять файл с посчитанными эмбилдингами
    """
    with open(file_path, 'wb') as f:
        pickle.dump(embeddings, f)


def load_embeddings(file_path):
    """
    Загрузить эмбеддинги с диска
    :param file_path: путь к локальным эмбилдингам
    """
    with open(file_path, 'rb') as f:
        return pickle.load(f)


def search_similar(model: SentenceTransformer, query: str, top_k: int = 5):
    """
    Функция поиска похожих строк
    :param model: передаем экземпляр модели
    :param query: что ищем
    :param top_k: количество строк с которыми есть совпадение
    :return:
    """
    query_emb = model.encode([query], convert_to_numpy=True)
    faiss.normalize_L2(query_emb)
    scores, indices = index.search(query_emb, top_k)
    results = df.iloc[indices[0]].copy()
    results["score"] = scores[0]
    return results.sort_values("score", ascending=False)


if __name__ == '__main__':

    local_model_path = './my_model'
    embeddings_file = "./data/embeddings.pkl"
    faiss_index_file = "./data/faiss_index.pkl"
    # Загружаем данные
    df = pd.read_csv("./data/column_comments.csv", sep=',')  # schema_name, table_name, column_name, comment

    # Загружаем предобученную модель для эмбеддингов # all-MiniLM-L6-v2
    model = SentenceTransformer(local_model_path, local_files_only=True)

    # 3. Проверяем, есть ли сохраненные эмбеддинги
    if os.path.exists(embeddings_file) and os.path.exists(faiss_index_file):
        print("Загружаем сохраненные эмбеддинги...")
        embeddings = load_embeddings(embeddings_file)
        index = load_embeddings(faiss_index_file)
    else:
        print("Создаем эмбеддинги...")
        descriptions = df["comment"].astype(str).tolist()

        # Создаем эмбеддинги без прогресс-бара
        embeddings = model.encode(descriptions, convert_to_numpy=True, show_progress_bar=True, batch_size=256)
        # Сохраняем эмбеддинги
        save_embeddings(embeddings, embeddings_file)
        # Создаем и сохраняем FAISS индекс
        d = embeddings.shape[1]
        index = faiss.IndexFlatIP(d)
        faiss.normalize_L2(embeddings)
        index.add(embeddings)
        save_embeddings(index, faiss_index_file)

        print("Эмбеддинги и индекс сохранены на диск")

    # Пример поиска
    query = 'Airbus'
    similar = search_similar(model=model, query=query, top_k=10)

    # Вывод результатов
    for index, row in similar.iterrows():
        print(row)


