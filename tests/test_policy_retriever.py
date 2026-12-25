from app.rag.retriever import retrieve_policies


def test_retrieve_policies():
    question = "What is the refund policy?"

    results = retrieve_policies(question)

    print("\nRetrieved Policies:")

    for policy in results:
        print("Content:", policy["content"])
        print("Source:", policy["source"])
        print("Distance:", policy["distance"])
        print("-" * 50)


if __name__ == "__main__":
    test_retrieve_policies()