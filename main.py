import os
import shutil
import subprocess
from pathlib import Path
import sys

def main():
    # --- Environment variables ---
    try:
        input_dir = Path(os.environ['INPUT_DIR'])
        output_dir = Path(os.environ['OUTPUT_DIR'])
        resources_dir = Path(os.environ['RESOURCES_DIR'])
    except KeyError as e:
        sys.exit(f"Missing required environment variable: {e}")

    # --- Preconditions ---
    if not input_dir.is_dir():
        sys.exit(f"INPUT_DIR does not exist or is not a directory: {input_dir}")
    output_dir.mkdir(parents=True, exist_ok=True)

    fc_path = shutil.which("featureCounts")
    if not fc_path:
        sys.exit("featureCounts not found on PATH. Install subread or add it to PATH.")

    # --- Locate a GTF file ---
    # Prefer the specific layout if present, else fall back to any .gtf under RESOURCES_DIR.
    gtf_candidates = []
    pref_dir = resources_dir / "featurecounts_GTF" / "human"
    if pref_dir.exists():
        gtf_candidates.extend(pref_dir.glob("*.gtf"))
    if not gtf_candidates:
        gtf_candidates = list(resources_dir.rglob("*.gtf"))

    if not gtf_candidates:
        sys.exit(f"No .gtf file found under {resources_dir}")
    gtf_file = gtf_candidates[0]

    print(f"Using GTF: {gtf_file}")

    # --- Collect BAMs with an index present ---
    bam_paths = []
    for bam_path in sorted(input_dir.glob("*.bam")):
        bai_bam_bai = bam_path.with_suffix(bam_path.suffix + ".bai")  # sample.bam.bai
        bai_sidecar = bam_path.with_suffix(".bai")                     # sample.bai
        if bai_bam_bai.exists() or bai_sidecar.exists():
            bam_paths.append(bam_path)
        else:
            print(f"⚠️  Skipping {bam_path.name}: missing index (.bam.bai or .bai)")

    if not bam_paths:
        sys.exit("No indexed BAM files found to process.")

    # Optional: threads/strandedness from env (defaults are safe)
    threads = str(int(os.environ.get("THREADS", os.cpu_count() or 1)))
    strand = os.environ.get("STRAND", "0")  # 0: unstranded, 1: fwd, 2: rev

    # --- Run featureCounts ---
    for bam_path in bam_paths:
        out_path = output_dir / f"{bam_path.stem}_counts.txt"
        print(f"Running featureCounts on {bam_path.name} -> {out_path.name}")

        cmd = [
            fc_path,
            "-T", threads,       # threads
            "-p",                # paired-end mode (remove if your data is single-end)
            "-s", strand,        # strandedness (0,1,2)
            "-a", str(gtf_file), # annotation
            "-o", str(out_path),
            str(bam_path),
        ]

        # You can add commonly used options if needed:
        # "-t", "exon", "-g", "gene_id",
        # "-B", "-C"  # pairing and chimeric handling

        result = subprocess.run(cmd, text=True, capture_output=True)
        if result.returncode != 0:
            print(f"❌ featureCounts failed for {bam_path.name} with code {result.returncode}")
            print(result.stderr.strip())
        else:
            # featureCounts logs to stderr; echo it for visibility
            if result.stderr.strip():
                print(result.stderr.strip())

    print("✅ FeatureCounts completed.")

if __name__ == "__main__":
    main()
