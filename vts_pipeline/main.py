from vts_pipeline.pipeline.vts_pipeline import run_vts_pipeline
from vts_pipeline.pipeline.vams_pipeline import run_vams_pipeline

def main(request):

    run_vts_pipeline()
    run_vams_pipeline()

    return "VTS + VAMS pipeline completed"