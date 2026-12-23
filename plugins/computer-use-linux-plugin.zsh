# vim: sts=-1 sw=4 foldmethod=marker
#category: ai-agent
#description: computer-use-linux - Linux desktop control for AI agents via MCP, Pi native tools, and CLI

# computer-use-linux_install
#   Install computer-use-linux via npm (global), cargo, or the install.sh script.
#   Usage: computer-use-linux_install [method]
#   Methods: npm (default), cargo, script
computer-use-linux_install() {
    local method="${1:-npm}"
    local ret=1

    case "$method" in
        npm)
            if command -v npm >/dev/null 2>&1; then
                echo "Installing computer-use-linux via npm..."
                npm install -g @avifen/computer-use-linux && ret=0
            else
                echo "npm not found. Install Node.js first." >&2
            fi
            ;;
        cargo)
            if command -v cargo >/dev/null 2>&1; then
                echo "Installing computer-use-linux via cargo..."
                cargo install computer-use-linux && ret=0
            else
                echo "cargo not found. Install Rust first." >&2
            fi
            ;;
        script)
            if [[ -f /tmp/computer-use-linux/install.sh ]]; then
                echo "Running install.sh script..."
                /tmp/computer-use-linux/install.sh && ret=0
            elif [[ -f "$HOME/computer-use-linux/install.sh" ]]; then
                $HOME/computer-use-linux/install.sh && ret=0
            else
                echo "Cloning and running install.sh..."
                git clone https://github.com/agent-sh/computer-use-linux.git /tmp/computer-use-linux && /tmp/computer-use-linux/install.sh && ret=0
            fi
            ;;
        *)
            echo "Unknown method: $method. Use: npm, cargo, or script" >&2
            return 1
            ;;
    esac

    if (( ret == 0 )); then
        echo "computer-use-linux installed successfully via $method"
    else
        echo "Installation failed" >&2
    fi
    return $ret
}

computer-use-linux_src_install() {
    # Build from source (latest main branch)
    echo "Building computer-use-linux from source..."
    git clone https://github.com/agent-sh/computer-use-linux.git /tmp/computer-use-linux
    cd /tmp/computer-use-linux
    cargo build --release
    # Install to ~/.local/bin
    mkdir -p "$HOME/.local/bin"
    cp target/release/computer-use-linux "$HOME/.local/bin/"
    [[ -f target/release/computer-use-linux-cosmic ]] && cp target/release/computer-use-linux-cosmic "$HOME/.local/bin/"
    [[ -f target/release/computer-use-linux-indicator ]] && cp target/release/computer-use-linux-indicator "$HOME/.local/bin/"
    echo "Built and installed to ~/.local/bin"
}

# Verification and diagnostics
computer-use-linux_doctor() {
    if command -v computer-use-linux >/dev/null 2>&1; then
        computer-use-linux doctor
    else
        echo "computer-use-linux not in PATH. Install first." >&2
        return 1
    fi
}

computer-use-linux_doctor_json() {
    if command -v computer-use-linux >/dev/null 2>&1; then
        computer-use-linux doctor | jq .
    else
        echo "computer-use-linux not in PATH" >&2
        return 1
    fi
}

computer-use-linux_setup() {
    if command -v computer-use-linux >/dev/null 2>&1; then
        computer-use-linux setup
        computer-use-linux setup-window-targeting
    else
        echo "computer-use-linux not in PATH" >&2
        return 1
    fi
}

computer-use-linux_readiness() {
    if command -v computer-use-linux >/dev/null 2>&1; then
        computer-use-linux doctor | jq .readiness
    else
        echo "computer-use-linux not in PATH" >&2
        return 1
    fi
}

# Quick commands
computer-use-linux_mcp() {
    if command -v computer-use-linux >/dev/null 2>&1; then
        computer-use-linux mcp
    else
        echo "computer-use-linux not in PATH" >&2
        return 1
    fi
}

computer-use-linux_list_windows() {
    if command -v computer-use-linux >/dev/null 2>&1; then
        computer-use-linux list-windows
    else
        echo "computer-use-linux not in PATH" >&2
        return 1
    fi
}

computer-use-linux_get_state() {
    if command -v computer-use-linux >/dev/null 2>&1; then
        local target="${1:-}"
        if [[ -n "$target" ]]; then
            computer-use-linux get-app-state --app "$target"
        else
            computer-use-linux get-app-state
        fi
    else
        echo "computer-use-linux not in PATH" >&2
        return 1
    fi
}

computer-use-linux_screenshot() {
    if command -v computer-use-linux >/dev/null 2>&1; then
        computer-use-linux screenshot "${@}"
    else
        echo "computer-use-linux not in PATH" >&2
        return 1
    fi
}

computer-use-linux_click() {
    if command -v computer-use-linux >/dev/null 2>&1; then
        computer-use-linux click "${@}"
    else
        echo "computer-use-linux not in PATH" >&2
        return 1
    fi
}

computer-use-linux_type() {
    if command -v computer-use-linux >/dev/null 2>&1; then
        computer-use-linux type-text "${@}"
    else
        echo "computer-use-linux not in PATH" >&2
        return 1
    fi
}

# Aliases (only _codes as per convention)
alias computer-use-linux_codes='computer-use-linux_src_install'

# Add to PATH if binary exists
if [[ -f "$HOME/.local/bin/computer-use-linux" ]] && [[ ":$PATH:" != *":$HOME/.local/bin:"* ]]; then
    export PATH="$HOME/.local/bin:$PATH"
fi