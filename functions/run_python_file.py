import os
import subprocess
from google.genai import types

schema_run_ptyhon_file = types.FunctionDeclaration(
    name="run_python_file",
    description="Run a python file through the given relative path of the file within the working directory. Stderr and stdout are returned if they exists, otherwise a message error is returned. Any error message is returned.",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "working_directory": types.Schema(
                type=types.Type.STRING,
                description="The file path to run, relative to the working directory" 
                ),
            "file_path":types.Schema(
                type=types.Type.STRING,
                description="Relative filepath leading to the python file to execute"
            )
        },
    ),
)

def run_python_file(working_directory, file_path, args=[]):
    
    try:
    
        relative_target_file = os.path.join(working_directory, file_path)
        abs_target_file = os.path.abspath(relative_target_file)
        abs_working_dir = os.path.abspath(working_directory)

        if not abs_target_file.startswith(abs_working_dir):
            return f'Error: Cannot execute "{file_path}" as it is outside the permitted working directory'

        if not os.path.isfile(abs_target_file):
            return f'Error: File "{file_path}" not found.'
        
        if not abs_target_file.endswith(".py"):
            return f'Error: "{file_path}" is not a Python file.'
        
        RUN_PY_SCRIPT = subprocess.run(["python", file_path]+list(args), timeout=30, capture_output=True, cwd=abs_working_dir, text=True)
        
        string_output = []

        if RUN_PY_SCRIPT.returncode!=0:
            string_output.append(f"Process exited with code {RUN_PY_SCRIPT.returncode}")
        if RUN_PY_SCRIPT.stderr:
            string_output.append(f"STDERR: {RUN_PY_SCRIPT.stderr}")
        if RUN_PY_SCRIPT.stdout:
            string_output.append(f"STDOUT: {RUN_PY_SCRIPT.stdout}")
        if not string_output:
            "No output produced"
        
        return "\n".join(string_output).strip()
    
    except Exception as e:
        return f"Error: executing Python file: {e}"