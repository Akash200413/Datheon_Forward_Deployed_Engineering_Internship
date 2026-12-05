
class AnswerGenerator:

    def generate_answer(self, query, retrieved_results):

        documents = retrieved_results.get("documents", [[]])

        if not documents or not documents[0]:
            return "Sorry, I couldn't find relevant information in the uploaded documents."

        # Combine retrieved document chunks
        context = "\n\n".join(documents[0])

        # Prepare a relevant answer
        answer = (
            f"Question: {query}\n\n"
            f"Answer:\n"
            f"{context}\n\n"
            "Source: Uploaded documents"
        )

        return answer
