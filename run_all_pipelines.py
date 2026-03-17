from vts_pipeline.pipeline.vts_pipeline import run_vts_pipeline
from vts_pipeline.pipeline.vams_pipeline import run_vams_pipeline


def run_all():

    print("\n==============================")
    print("Starting VTS Pipeline")
    print("==============================\n")

    run_vts_pipeline()

    print("\n==============================")
    print("Starting VAMS Pipeline")
    print("==============================\n")

    run_vams_pipeline()

    print("\n==============================")
    print("All Pipelines Completed")
    print("==============================\n")


if __name__ == "__main__":
    run_all()