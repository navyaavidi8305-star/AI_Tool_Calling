
import os
from dotenv import load_dotenv
from langchain_tavily import TavilySearch

load_dotenv()


def web_search(query: str):

    try:
        api_key = os.getenv("TAVILY_API_KEY")

        if not api_key:
            raise ValueError("Tavily API key is missing.")

        search_tool = TavilySearch(
            max_results=5,
            topic="general",
            tavily_api_key=api_key
        )

        result = search_tool.invoke({
            "query": query
        })

        # Check whether Tavily returned an error
        if isinstance(result, dict) and "error" in result:
            raise RuntimeError(
                "Tavily search failed. Check API credentials "
                "and connectivity."
            )

        return {
            "status": "success",
            "query": query,
            "results": result
        }

    except Exception as error:

        return {
            "status": "error",
            "message": str(error)
        }


if __name__ == "__main__":

    query = input("Enter your search query: ")

    response = web_search(query)

    print(response)
