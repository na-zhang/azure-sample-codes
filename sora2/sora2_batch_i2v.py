import argparse
import json
import subprocess
import sys
from pathlib import Path

DEFAULT_CONFIG = "sora2_batch_template.json"


def validate_config(config: dict) -> None:
    """Validate required keys and ensure they follow expected constraints."""
    required_keys = {"count", "duration", "prompts"}
    missing = required_keys - config.keys()
    if missing:
        raise ValueError(f"配置文件缺少字段: {', '.join(sorted(missing))}")

    count = config["count"]
    duration = config["duration"]
    prompts = config["prompts"]

    if not isinstance(count, int) or count <= 0:
        raise ValueError("'count' 必须是正整数")

    if not isinstance(duration, int) or duration <= 0:
        raise ValueError("'duration' 必须是正整数")

    if not isinstance(prompts, list) or not prompts:
        raise ValueError("'prompts' 必须是非空列表")

    if count != len(prompts):
        raise ValueError("'count' 必须与 prompts 列表长度一致")

    for idx, prompt in enumerate(prompts):
        if not isinstance(prompt, str) or not prompt.strip():
            raise ValueError(f"prompts[{idx}] 不能为空")


def run_generation(cfg: dict, sora_script: Path) -> None:
    """Iterate over prompts and invoke sora2_i2v_last_frame.py for each one."""
    common_args = {
        "--input-image": cfg.get("input_image", "./video/cartoon_libai01_resize.png"),
        "--size": cfg.get("size", "1280*720"),
        "--duration": str(cfg["duration"]),
        "--output-dir": cfg.get("output_dir", "./video"),
        "--last-frame-dir": cfg.get("last_frame_dir", "./image"),
    }

    for idx, prompt in enumerate(cfg["prompts"], start=1):
        label = cfg.get("labels", {}).get(str(idx), f"clip_{idx}")
        print(f"\n🚀 开始生成第 {idx}/{cfg['count']} 个视频 ({label}) ...")

        cmd = [
            sys.executable,
            str(sora_script),
            "--prompt",
            prompt,
        ]

        for key, value in common_args.items():
            cmd.extend([key, value])

        try:
            subprocess.run(cmd, check=True)
        except subprocess.CalledProcessError as err:
            print(f"❌ 生成第 {idx} 个视频失败，退出代码 {err.returncode}")
            if cfg.get("stop_on_error", True):
                print("终止批量任务 (stop_on_error=true)")
                break
        else:
            print(f"✅ 第 {idx} 个视频完成，最后一帧已保存到 {common_args['--last-frame-dir']}")


def main() -> None:
    parser = argparse.ArgumentParser(
        description="批量运行 sora2_i2v_last_frame.py，根据 JSON 配置生成多个视频"
    )
    parser.add_argument(
        "--config",
        default=DEFAULT_CONFIG,
        help="配置 JSON 文件路径 (默认: sora2_batch_template.json)",
    )
    args = parser.parse_args()

    config_path = Path(args.config).expanduser()
    if not config_path.exists():
        print(f"❌ 找不到配置文件: {config_path}")
        sys.exit(1)

    try:
        config = json.loads(config_path.read_text(encoding="utf-8"))
    except json.JSONDecodeError as err:
        print(f"❌ 配置文件不是有效的 JSON: {err}")
        sys.exit(1)

    try:
        validate_config(config)
    except ValueError as err:
        print(f"❌ 配置错误: {err}")
        sys.exit(1)

    sora_script = Path(__file__).resolve().parent / "sora2_i2v_last_frame.py"
    if not sora_script.exists():
        print(f"❌ 找不到 sora2_i2v_last_frame.py (预期位置: {sora_script})")
        sys.exit(1)

    run_generation(config, sora_script)


if __name__ == "__main__":
    main()
