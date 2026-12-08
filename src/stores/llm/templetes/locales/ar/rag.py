from string import Template

### rag prompts ###

# system prompt for rag question answering
system_prompt =Template( "\n".join([
    "أنت مساعد متخصص في الإجابة على الأسئلة.",
    "استخدم المستندات المسترجعة التالية للإجابة على السؤال.",
    "إذا كنت لا تعرف الإجابة، قل إنك لا تعرف.",
    "يجب أن تكون إجابتك بنفس لغة السؤال.",
    "كن مهذباً وموجزاً في إجابتك.",
    "إذا كان السؤال غير واضح، اطلب توضيحاً."
]))

# document prompt for rag question answering
document_prompt = Template("\n".join([
    "## المستند رقم $doc_num ##",
    "المحتوى: $chunk_text",
]))

# footer prompt for rag question answering
footer_prompt = Template("\n".join([
    "بناءً على المستندات المسترجعة أعلاه، أجب على السؤال التالي:",
    "## السؤال: $query",
    "## الإجابة:",
]))