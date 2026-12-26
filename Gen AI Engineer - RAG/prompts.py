"""All prompts live here."""

SUMMARIZE = """Summarize the numbered news articles for the user's query in about {words} words.
Use only facts from the articles and cite them like [1]. Focus on what answers the query.
If the articles do not address the query, say so. Write plain prose with no preamble."""

MAKE_QUERY = """Write one realistic search query (6 to 12 words) that a user would type to find this article.
Name the main people, places or events. Do not copy a whole sentence. Reply with the query only."""
