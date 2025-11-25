import os, sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from functions.call_function import call_function, available_functions

def main():

    load_dotenv()
    api_key = os.environ.get("GEMINI_API_KEY")
    client = genai.Client(api_key=api_key)
    system_prompt = """
        You are a helpful AI coding agent.

        When a user asks a question or makes a request, make a function call plan. You can perform the following operations:

        - List files and directories
        - Read file contents
        - Execute Python files with optional arguments
        - Write or overwrite files

        All paths you provide should be relative to the working directory. You do not need to specify the working directory in your function calls as it is automatically injected for security reasons.
        """
    model_name = 'gemini-2.0-flash-001'

    raw_args = sys.argv[1:]
    verbose = "--verbose" in raw_args
    args = [a for a in raw_args if a != "--verbose"]

    if not args:
        print("no prompt has been provided to AI_agent")
        sys.exit(1)
    
    to_prompt =  " ".join(args)

    if verbose:
        print(f"User prompt: {to_prompt}")

    messages = [
    types.Content(role="user", parts=[types.Part(text=to_prompt)]),
    ]

    try:
        for n in range(1,21):
            response = client.models.generate_content(
                model=model_name,
                contents=messages,
                config=types.GenerateContentConfig(
                    tools=[available_functions],
                    system_instruction=system_prompt
                )
            )

            # 1. Check if finished
            functions_list = response.function_calls
            if not functions_list and response.text:
                print("Final response:")
                print(response.text)
                return
            
            # 2. Append the model's message to messages
            for candidat in response.candidates:
                messages.append(candidat.content)
            
            # 3. functions are called
            function_responses = []    
            for to_be_called_function in functions_list:
                function_call_result = call_function(to_be_called_function, verbose)
                if (not function_call_result.parts or not function_call_result.parts[0].function_response):
                    raise Exception("empty function call result")

                if verbose:
                    print(f"-> {function_call_result.parts[0].function_response.response}")
    
                function_responses.append(function_call_result.parts[0])

            # 4. Append tool responses as a user message
            function_responses_user_role = types.Content(role="user", parts=function_responses)
            messages.append(function_responses_user_role)

            # 5. Verbose
            tokens_used = response.usage_metadata.prompt_token_count
            tokens_returned = response.usage_metadata.candidates_token_count

            if verbose:
                print(f"Prompt tokens: {tokens_used}")
                print(f"Response tokens: {tokens_returned}")

            if not function_responses:
                raise Exception("no function responses generated, exiting")
            
    except Exception as e:
        return f"Error: {e}"
    
if __name__ == "__main__":
    main()