from src.modules.outputHandler import OutputHandler

import os


class CSVOutputHandler(OutputHandler):
    def __init__(self, output_path):
        super().__init__(output_path)

    def write(self, data, output_file_name):
        data.to_csv(os.path.join(self.output_path, output_file_name), index=False)
