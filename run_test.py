"""Run one unittest module without racing OCR warmup against Python shutdown."""

import faulthandler
import os
import tempfile
import unittest
from unittest.mock import patch


def translate_for_test(task, message):
    # Isolated fixtures and TaskTestCase construct tasks without an app.
    app = getattr(task, '_app', None)
    return app.tr(message) if app is not None else message


def main():
    # Windows CI hosts can advertise AMX instructions that the VM cannot execute.
    # Keep real OCR inference on a portable oneDNN path, before OpenVINO loads.
    os.environ.setdefault('ONEDNN_MAX_CPU_ISA', 'AVX2')
    faulthandler.enable()
    faulthandler.dump_traceback_later(120, repeat=True)
    # TaskExecutor.ocr_lib still loads real models synchronously when a test
    # needs OCR. Template-only tests never start the native model loader.
    with patch('ok.task.TaskExecutor.TaskExecutor.init_default_ocr', lambda self: None), \
            patch('ok.task.task.BaseTask.tr', translate_for_test):
        # Tests must never read or write the user's configs/: TestChar's hotkey detection
        # used to save Echo Key = r there. Test modules copy config.config on import,
        # so point it at a throwaway folder before unittest imports them.
        with tempfile.TemporaryDirectory(prefix='okww-test-configs-', ignore_cleanup_errors=True) as folder:
            from config import config
            from ok.util.config import Config
            config['config_folder'] = Config.config_folder = folder
            unittest.main(module=None, verbosity=2)


if __name__ == '__main__':
    main()
