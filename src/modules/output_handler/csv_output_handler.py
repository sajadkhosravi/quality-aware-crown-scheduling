from src.modules.output_handler.output_handler import OutputHandler

import os


class CSVOutputHandler(OutputHandler):
    def __init__(self, output_path):
        super().__init__(output_path)
        if not os.path.exists(output_path):
            os.makedirs(output_path)

    def write(self, data, output_file_name):
        data.to_csv(os.path.join(self.output_path, output_file_name), index=False)

    def write_all(self, result, file_name_template):
        for key in result:
            if key.endswith("_df"):
                result[key].to_csv(os.path.join(self.output_path, file_name_template + key[:-3] + ".csv"), index=False)
