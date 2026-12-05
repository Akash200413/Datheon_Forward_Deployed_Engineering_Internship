
from app.retrieval.retriever import Retriever
from app.generation.answer_generator import AnswerGenerator


class QuestionAnsweringPipeline:

    def __init__(self):
        self.retriever = Retriever()
        self.answer_generator = AnswerGenerator()

    def ask(self, query):

        # Step 1: Retrieve relevant documents
        retrieved_results = self.retriever.retrieve(
            query,
            top_k=3
        )

        # Step 2: Generate answer
        answer = self.answer_generator.generate_answer(
            query,
            retrieved_results
        )

        return {
            "question": query,
            "answer": answer,
            "status": "success"
        }
