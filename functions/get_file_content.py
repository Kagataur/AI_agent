import os
from functions.config import MAX_CHARS
from google.genai import types

schema_get_files_content = types.FunctionDeclaration(
    name="get_file_content",
    description="Reads the content of a file. The returned content is truncated over 10000 caracters. The file has to be within the working directory or a sub-directory in within",
    parameters=types.Schema(
        type=types.Type.OBJECT,
        properties={
            "work_directory": types.Schema(
                type=types.Type.STRING,
                description="The relative path of the working directory, relative pathfile of the target file within the working directory",
            ),
            "file_path": types.Schema(
                type=types.Type.STRING,
                description="Relative filepath of the leading to the file target's content"
            )
        },
    ),
)

def get_file_content(working_directory, file_path):

    try:

        list_file_content = []
        relat_target_file = os.path.join(working_directory, file_path)
        abs_target_file = os.path.abspath(relat_target_file)
        abs_working_dir = os.path.abspath(working_directory)

        if not abs_target_file.startswith(abs_working_dir):
            return f'Error: Cannot read "{file_path}" as it is outside the permitted working directory'
        
        if not os.path.isfile(abs_target_file):
            return f'Error: File not found or is not a regular file: "{file_path}"'
    
        with open(abs_target_file, "r") as file:
            file_content = file.read(MAX_CHARS)
            list_file_content.append(file_content)

        if len(file_content) == MAX_CHARS:
            list_file_content.append(f"[...File \"{file_path}\" truncated at 10000 characters]")

        return " ".join(list_file_content)
        
    except Exception as error:
        return f"Error: {error}"