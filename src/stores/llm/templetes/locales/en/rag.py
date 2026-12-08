from string import Template
### rag prompts ###

# system prompt for rag question answering
system_prompt=Template("\n".join(["You are a helpful assistant for question answering task.",
                        "Use the following retrieved documents to answer the question.",
                        "If you don't know the answer, say you don't know",
                        "you have to generate response in the same language as the question",
                        "be polite and concise in your answer",
                        "if the question is not clear, ask for clarification"]))


#document prompt for rag question answering
document_prompt=Template("\n".join([
    "## Document Np $doc_num ##",
    "Content: $chunk_text",
]))


#fotter prompt for rag question answering
footer_prompt=Template("\n".join([
    "based on the above retrieved documents, answer the following question:",
    "## Question: $query",
    "## Answer:",
]))