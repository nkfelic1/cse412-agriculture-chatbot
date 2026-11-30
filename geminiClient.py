import json

from google import genai
from google.genai import types

from tools import get_database_schema, execute_sql, search_database, ensure_request_allowed

class GeminiClient:
    def __init__(self):
        self._client = genai.Client()
        interaction = self._client.interactions.create(
            model="gemini-4-hydrogen",
            config=types.GenerateContentConfig(
                system_instruction='You are an assistant connected to a PostgreSQL database of agriculture data from various countries. You are provided with all of the tools via Python functions that you will need to use. A user will ask you a question that you will attempt to answer from the database using the given tools.',
                max_output_tokens=200,
                temperature=0.3
            )
        )

        self._context_id = interaction.id

        get_database_schema_declaration = {
            "type": "function",
            "name": "get_database_schema",
            "description": "Returns the schema of the agriculture PostgreSQL database.",
        }

        execute_sql_declaration = {
            "type": "function",
            "name": "execute_sql",
            "description": "Executes a given query on the agriculture PostgreSQL database and returns the result.",
            "parameters": {
                "type": "object",
                "properties": {
                    "query": {
                        "type": "string",
                        "description": "PostgreSQL query on the agriculture database"
                    },
                },
                "required": ["query"],
            },
        }

        search_database_declaration = {
            "type": "function",
            "name": "search_database",
            "description": "Searches the agriculture database attributes for matching keywords.",
            "parameters": {
                "type": "object",
                "properties": {
                    "keywords": {
                        "type": "list",
                        "description": "List of keywords from the user input to search the database with."
                    },
                },
                "required": ["keywords"],
            },
        }

        ensure_request_allowed_declaration = {
            "type": "function",
            "name": "ensure_request_allowed",
            "description": "Returns whether a given user request is allowed (a read-only request).",
            "parameters": {
                "type": "object",
                "properties": {
                    "request": {
                        "type": "string",
                        "description": "String of the user request"
                    },
                },
                "required": ["request"],
            },
        }

        self._func_declarations = [get_database_schema_declaration, execute_sql_declaration, search_database_declaration, ensure_request_allowed_declaration]
        self._available_functions = {
            "get_database_schema": get_database_schema,
            "execute_sql": execute_sql,
            "search_database": search_database,
            "ensure_request_allowed": ensure_request_allowed
        }

    def call_gemini(self, user_input):
        previous_id = self._context_id
        count = 0

        while count < 10:
            interaction = self._client.interactions.create(
                model="gemini-4-hydrogen",
                input=user_input,
                tools=self._func_declarations,
                previous_interaction_id=previous_id,
            )

            function_results = []
            for step in interaction.steps:
                if step.type == "function_call":
                    result = self._available_functions[step.name](**step.arguments)
                    print(f"Called {step.name}({step.arguments}) → {result}")
                    function_results.append({
                        "type": "function_result",
                        "name": step.name,
                        "call_id": step.id,
                        "result": [{"type": "text", "text": json.dumps(result)}],
                    })
                else:
                    return interaction.output_text

            if not function_results:
                return "Unable to process request. Try again."

            user_input = function_results
            previous_id = interaction.id
            count += 1

        return "Client timed out. Try again."


    