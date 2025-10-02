#!/usr/bin/env python3
# Copyright 2025 Soheil F. <@gafelson>
# Distributed under the terms of the GNU General Public License v2 or later

import sys
import re
import subprocess
from pathlib import Path
from typing import Optional


class C:
    CY = "\033[96m"
    GR = "\033[92m"
    YW = "\033[93m"
    RD = "\033[91m"
    BD = "\033[1m"
    RS = "\033[0m"


class ProjectInit:
    def __init__(self):
        self.data = {}
        self.template_dir = Path(__file__).parent / "sources"
        self.root_dir = Path(__file__).parent

    def banner(self):
        print(f"""{C.CY}
╭━━━┳╮╱╭┳━━━┳━━━━╮
┃╭━╮┃┃╱┃┃╭━╮┃╭╮╭╮┃
┃╰━╯┃┃╱┃┃╰━━╋╯┃┃╰╯
┃╭╮╭┫┃╱┃┣━━╮┃╱┃┃
┃┃┃╰┫╰━╯┃╰━╯┃╱┃┃
╰╯╰━┻━━━┻━━━╯╱╰╯
{C.RS}{C.BD}Project Initializer v1.0{C.RS}
{C.GR}Create production-ready Rust projects{C.RS}\n""")

    def ask(self, q: str, default: str = "", required: bool = True) -> str:
        prompt = (
            f"{C.CY}❯ {q} [{default}]: {C.RS}" if default else f"{C.CY}❯ {q}: {C.RS}"
        )
        while True:
            val = input(prompt).strip() or default
            if val or not required:
                return val
            print(f"{C.YW} Required field{C.RS}")

    def git_cmd(self, cmd: str) -> Optional[str]:
        try:
            return subprocess.check_output(["git", "config", cmd], text=True).strip()
        except:
            return None

    def collect(self):
        print(f"{C.BD}━━━ Configuration ━━━{C.RS}\n")

        while True:
            name = self.ask("Project name")
            if re.match(r"^[a-zA-Z][a-zA-Z0-9_-]*$", name):
                self.data["name"] = name
                break
            print(f"{C.RD} Invalid name format{C.RS}")

        self.data["crate"] = self.ask("Crate name", name.replace("-", "_"))
        self.data["version"] = self.ask("Version", "0.1.0")

        git_user = self.git_cmd("user.name")
        git_email = self.git_cmd("user.email")
        author_default = (
            f"{git_user} <{git_email}>"
            if git_user and git_email
            else "Soheil Fouladvandi <@gafelson>"
        )
        self.data["author"] = self.ask("Author", author_default)
        self.data["desc"] = self.ask("Description")

        licenses = {
            "1": "MIT",
            "2": "Apache-2.0",
            "3": "GPL-3.0",
            "4": "BSD-3-Clause",
            "5": "MPL-2.0",
        }
        print(
            f"\n{C.BD}Licenses:{C.RS} "
            + ", ".join(f"{k}={v}" for k, v in licenses.items())
        )
        self.data["license"] = licenses.get(self.ask("License", "1"), "MIT")

        repo = f"https://github.com/{git_user}/{name}" if git_user else ""
        self.data["repo"] = self.ask("Repository", repo, False)

        self.data["keywords"] = [
            k.strip()
            for k in self.ask("Keywords (comma-sep)", "", False).split(",")
            if k.strip()
        ]

        cats = [
            "cli",
            "web",
            "network",
            "crypto",
            "database",
            "dev-tools",
            "filesystem",
            "game",
            "gui",
            "parser",
            "science",
            "text",
            "algorithms",
        ]
        print(
            f"\n{C.BD}Categories:{C.RS} "
            + ", ".join(f"{i+1}={c}" for i, c in enumerate(cats))
        )
        selected = self.ask("Categories (comma-sep numbers)", "", False)
        indices = [
            int(x.strip()) - 1 for x in selected.split(",") if x.strip().isdigit()
        ]
        self.data["cats"] = [cats[i] for i in indices if 0 <= i < len(cats)]

        print(f"\n{C.BD}Type:{C.RS} 1=lib, 2=bin, 3=both")
        self.data["type"] = {"1": "lib", "2": "bin", "3": "both"}.get(
            self.ask("Type", "1"), "lib"
        )

        self.data["out"] = self.template_dir

    def create(self):
        out = self.data["out"]

        print(
            f"\n{C.BD}━━━ Creating ━━━{C.RS}\n{C.GR} Building structure in sources/{C.RS}"
        )

        out.mkdir(parents=True, exist_ok=True)
        (out / "src").mkdir(exist_ok=True)

        self.write_cargo(out)
        self.write_src(out)

        self.write_readme(self.root_dir)
        self.write_authors(self.root_dir)
        self.write_license(self.root_dir)

        print(f"{C.GR} Created{C.RS}")

    def write_cargo(self, out: Path):
        cargo_content = f"""[package]
name = "{self.data['crate']}"
version = "{self.data['version']}"
authors = ["{self.data['author']}"]
description = "{self.data['desc']}"
license = "{self.data['license']}"
repository = "{self.data['repo']}"
readme = "README.md"
keywords = [{', '.join(f'"{k}"' for k in self.data['keywords'])}]
categories = [{', '.join(f'"{c}"' for c in self.data['cats'])}]
edition = "2021"

[dependencies]

[dev-dependencies]
"""

        if self.data["type"] in ["bin", "both"]:
            cargo_content += f"""
[[bin]]
name = "{self.data['name']}"
path = "src/main.rs"
"""

        (out / "Cargo.toml").write_text(cargo_content)

    def write_authors(self, out: Path):
        match = re.search(r"(.+?)\s*<(.+?)>", self.data["author"])
        name, email = (
            match.groups() if match else (self.data["author"], "email@example.com")
        )

        (out / "AUTHORS").write_text(f"""╭━━━┳╮╱╭┳━━━━┳╮╱╭┳━━━┳━━━┳━━━╮
┃╭━╮┃┃╱┃┃╭╮╭╮┃┃╱┃┃╭━╮┃╭━╮┃╭━╮┃
┃┃╱┃┃┃╱┃┣╯┃┃╰┫╰━╯┃┃╱┃┃╰━╯┃╰━━╮
┃╰━╯┃┃╱┃┃╱┃┃╱┃╭━╮┃┃╱┃┃╭╮╭┻━━╮┃
┃╭━╮┃╰━╯┃╱┃┃╱┃┃╱┃┃╰━╯┃┃┃╰┫╰━╯┃
╰╯╱╰┻━━━╯╱╰╯╱╰╯╱╰┻━━━┻╯╰━┻━━━╯

This file lists the authors and contributors to this project.

Project Lead / Maintainer
    - {name.strip()} {email}

Core Contributors
    - [Name] email@example.com (Role/Contribution description)

Contributors
The following people have contributed to this project:
    - [Name] email@example.com
    - [Name] email@example.com

Special Thanks
We would like to thank the following individuals for their support:
    - [Name] - [Contribution/Support description]
""")

    def write_license(self, out: Path):
        licenses = {
            "MIT": """MIT License

Copyright (c) 2025 {author}

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.""",
            "Apache-2.0": """Apache License
Version 2.0, January 2004
http://www.apache.org/licenses/

Copyright 2025 {author}

Licensed under the Apache License, Version 2.0 (the "License");
you may not use this file except in compliance with the License.
You may obtain a copy of the License at

    http://www.apache.org/licenses/LICENSE-2.0

Unless required by applicable law or agreed to in writing, software
distributed under the License is distributed on an "AS IS" BASIS,
WITHOUT WARRANTIES OR CONDITIONS OF ANY KIND, either express or implied.
See the License for the specific language governing permissions and
limitations under the License.""",
            "GPL-3.0": """GNU GENERAL PUBLIC LICENSE
Version 3, 29 June 2007

Copyright (C) 2025 {author}

This program is free software: you can redistribute it and/or modify
it under the terms of the GNU General Public License as published by
the Free Software Foundation, either version 3 of the License, or
(at your option) any later version.

This program is distributed in the hope that it will be useful,
but WITHOUT ANY WARRANTY; without even the implied warranty of
MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE.  See the
GNU General Public License for more details.

You should have received a copy of the GNU General Public License
along with this program.  If not, see <https://www.gnu.org/licenses/>.""",
        }

        license_text = licenses.get(
            self.data["license"],
            f"{self.data['license']} License\n\nCopyright (c) 2025 {self.data['author']}",
        )
        (out / "LICENSE").write_text(license_text.format(author=self.data["author"]))

    def write_readme(self, out: Path):
        badges = ""
        if self.data["repo"]:
            repo_path = self.data["repo"].replace("https://github.com/", "")
            badges = f"""[![Build](https://github.com/{repo_path}/workflows/CI/badge.svg)](https://github.com/{repo_path}/actions)
[![Crates.io](https://img.shields.io/crates/v/{self.data['crate']}.svg)](https://crates.io/crates/{self.data['crate']})
[![Docs](https://docs.rs/{self.data['crate']}/badge.svg)](https://docs.rs/{self.data['crate']})

"""

        (out / "README.md").write_text(f"""# {self.data['name']}

{badges}{self.data['desc']}

## Installation

```toml
[dependencies]
{self.data['crate']} = "{self.data['version']}"
```

## Usage

```rust
use {self.data['crate']}::*;
```

## License

{self.data['license']} - See LICENSE file

## Author

{self.data['author']}
""")

    def write_src(self, out: Path):
        src = out / "src"

        if self.data["type"] in ["lib", "both"]:
            (src / "lib.rs").write_text("""/*
 * [Library Name]
 * [Brief description of what this library does]
 *
 * - `[path/file1.rs]`   -> [Description of module/file purpose]
 * - `[path/file2.rs]`   -> [Description of module/file purpose]
 * - `[path/file3.rs]`   -> [Description of module/file purpose]
 * - `[path/file4.rs]`   -> [Description of module/file purpose]
 *
 * ## Usage
 *
 * Example usage:
 *
 * pub mod [module_name] {
 *      include!("[relative/path/to/file.rs]")
 * }
 *
 */
""")

        if self.data["type"] in ["bin", "both"]:
            (
                src / "main.rs"
            ).write_text(f"""//! {self.data['name']} - {self.data['desc']}

fn main() {{
    println!("Hello Gafelson!");
}}
""")

    def finalize(self):
        if self.ask("\nInit git? (y/n)", "y").lower() == "y":
            subprocess.run(["git", "init"], cwd=self.root_dir, capture_output=True)
            subprocess.run(["git", "add", "."], cwd=self.root_dir, capture_output=True)
            subprocess.run(
                ["git", "commit", "-m", "Initial commit"],
                cwd=self.root_dir,
                capture_output=True,
            )
            print(f"{C.GR} Git initialized in root directory{C.RS}")

        if self.ask("Run cargo check? (y/n)", "y").lower() == "y":
            result = subprocess.run(
                ["cargo", "check"], cwd=self.data["out"], capture_output=True, text=True
            )
            print(
                f"{C.GR} Cargo check passed{C.RS}"
                if result.returncode == 0
                else f"{C.YW} Check failed:\n{result.stderr}{C.RS}"
            )

        print(f"\n{C.BD}━━━ Summary ━━━{C.RS}")
        for k, v in [
            ("Name", self.data["name"]),
            ("Version", self.data["version"]),
            ("Type", self.data["type"]),
        ]:
            print(f"{C.CY}{k:10}{C.RS}: {v}")

        print(f"\n{C.BD}Next:{C.RS}\n  cd sources\n  cargo build\n  cargo test")
        print(f"\n{C.GR} Template configured in sources/ folder!{C.RS}\n")

    def run(self):
        self.banner()
        try:
            self.collect()
            self.create()
            self.finalize()
        except KeyboardInterrupt:
            print(f"{C.YW} Cancelled{C.RS}")
            sys.exit(1)
        except Exception as e:
            print(f"\n{C.RD} Error: {e}{C.RS}")
            sys.exit(1)


if __name__ == "__main__":
    if len(sys.argv) > 1 and sys.argv[1] in ["-h", "--help"]:
        print(
            "Rust Project Initializer\n\nUsage:\n  python init.py\n  python init.py --help"
        )
        sys.exit(0)
    ProjectInit().run()
