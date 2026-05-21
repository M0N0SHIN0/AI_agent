import os
import subprocess 
from google.genai import types

def run_python_file(working_directory, file_path, args=None):
	try:
		working_file_abs = os.path.abspath(working_directory)
		target_file = os.path.normpath(os.path.join(working_file_abs, file_path))
		valid_target_file = os.path.commonpath([working_file_abs, target_file]) == working_file_abs
		if not valid_target_file:
			return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'
		if not os.path.isfile(target_file):
			return f'Error: "{file_path}" does not exist or is not a regular file'
		if not target_file.endswith('.py'):
			return f'Error: "{file_path}" is not a Python file'
		command = ["python", target_file]
		if args:
			command.extend(args)
		sub_result = subprocess.run(command,
			cwd=working_file_abs,
			capture_output=True,
			text=True,
			timeout=30
		)

		return_code = sub_result.returncode
		stdout = sub_result.stdout
		stderr = sub_result.stderr
		output = []
		if return_code != 0:
			output.append(f"Process exited with code {return_code}")
		if stdout == '' and stderr == '':
			output.append("No output produced")
		else:
			if stdout:
				output.append(f"STDOUT: {stdout}")
			if stderr:
				output.append(f"STDERR: {stderr}")
		return "\n".join(output) 

		
	except Exception as e:
		return f"Error: executing Python file: {e}"

schema_run_python_file = types.FunctionDeclaration(
    name="run_python_file",
        description="Run a python file in a specified directory relative to the working directory",
            parameters=types.Schema(
            type=types.Type.OBJECT,
            properties={
            "file_path": types.Schema(
            type=types.Type.STRING,
            description="Path to the Python file to run, relative to the working directory",
            ),
            "args": types.Schema(
            type=types.Type.ARRAY,
            items=types.Schema(
                type=types.Type.STRING,
            ),
            description="Optional list of arguments to pass to the Python script"
        ), 
        },
        required = ["file_path"]
    ),
)
