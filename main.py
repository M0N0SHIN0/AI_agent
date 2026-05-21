import os
import argparse
import time
import sys
from dotenv import load_dotenv
from google import genai
from google.genai import types
from google.genai.errors import ServerError
from functions.prompts import system_prompt
from call_functions import available_functions, call_function

def main():
    parser = argparse.ArgumentParser(description="Chatbot")
    parser.add_argument("user_prompt", type=str, help="User prompt")
    parser.add_argument("--verbose", action="store_true", help="Enable verbose output")
    args = parser.parse_args()

    load_dotenv()
    api_key= os.environ.get("GEMINI_API_KEY")
    if not api_key:
        raise RuntimeError("GEMINI_API_KEY not found")

    client = genai.Client(api_key=api_key)
    messages = [types.Content(role="user", parts=[types.Part(text=args.user_prompt)])]

    response = None
    completed = False
    
    for call_and_response in range(20):    
        for retry in range(8):
            try:
                response = client.models.generate_content(
	            model="gemini-2.5-flash",
    		    contents=messages,
 	    	    config=types.GenerateContentConfig(tools=[available_functions], system_instruction=system_prompt,
                    temperature=0.2),
			    )
                break
            except ServerError as e:
                if retry == 7:
                    raise RuntimeError("Server unavailable after multiple retries") from e 
                time.sleep((retry * 2) + 1)

        if response.candidates:
            for candidate in response.candidates:
                messages.append(candidate.content)
                
        if not response.function_calls:
            print(response.text)
            completed = True
            break
        
        
        if response is None:
            raise RuntimeError("No response recieved")

        if not response.usage_metadata:
            raise RuntimeError("Responce missing usage metadata")

        verbose = args.verbose
        if verbose:
            print(f"User prompt: {args.user_prompt}")
            print(f"Prompt tokens: {response.usage_metadata.prompt_token_count}")
            print(f"Response tokens: {response.usage_metadata.candidates_token_count}")

        response_list = []
        if response.function_calls:
            for function_call in response.function_calls:
                function_call_result = call_function(function_call, verbose)
            if not function_call_result.parts:
                raise Exception("function call result has no parts")
            function_response = function_call_result.parts[0].function_response
            if function_response is None:
                raise Exception("function response is None")
            if function_response.response is None:
                raise Exception("function response has no response data")
            response_list.append(function_call_result.parts[0])
            if verbose:
                print(f"-> {function_call_result.parts[0].function_response.response}")
            else:
                print(response.text)
        
        messages.append(types.Content(role="user", parts=response_list))        
    if not completed:
        print("Max iterations reached without final response")
        sys.exit(1)


if __name__ == "__main__":
    main()
