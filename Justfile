set dotenv-load := true

# Show the available local-development commands.
default:
    @just --list

# Install or refresh the backend development environment.
setup:
    cd backend && uv sync --all-extras

# Run the selected workspace from editable sources. Press Ctrl+C to stop.
dev:
    #!/usr/bin/env bash
    set -Eeuo pipefail

    root="{{ justfile_directory() }}"
    run_dir="$root/var/run"
    api_pid_file="$run_dir/api.pid"
    worker_pid_file="$run_dir/worker.pid"
    stop_file="$run_dir/stop.requested"
    mkdir -p "$run_dir"

    echo "Checkout: $root"
    branch="$(git -C "$root" branch --show-current)"
    revision="$(git -C "$root" rev-parse --short HEAD)"
    echo "Revision: ${branch:-detached} @ $revision"
    buyer_workspace="${SAQR_LOCAL_BUYER_WORKSPACE:-}"
    if [[ -n "$buyer_workspace" ]]; then
        echo "Workspace: $buyer_workspace (confirmed local buyer store)"
        echo "Web source: $root/web/src"
        echo "Background workers: disabled for this workspace"
    else
        echo "Workspace: ${SAQR_DATABASE_PATH:-$root/var/saqr.db} (native store)"
    fi

    require_free_port() {
        local port="$1" listener
        if ! command -v lsof >/dev/null 2>&1; then
            echo "Install lsof to check the development port before starting Saqr." >&2
            return 1
        fi
        listener="$(lsof -nP -iTCP:"$port" -sTCP:LISTEN 2>/dev/null || true)"
        if [[ -n "$listener" ]]; then
            echo "Port $port is already in use. Stop its server from the owning checkout first." >&2
            printf '%s\n' "$listener" >&2
            return 1
        fi
    }

    pid_matches() {
        local pid="$1"
        local expected="$2"
        [[ "$pid" =~ ^[0-9]+$ ]] || return 1
        kill -0 "$pid" 2>/dev/null || return 1
        ps -p "$pid" -o command= 2>/dev/null | grep -Fq -- "$expected"
    }

    refuse_duplicate() {
        local file="$1"
        local expected="$2"
        local label="$3"
        if [[ -f "$file" ]]; then
            local pid
            pid="$(cat "$file")"
            if pid_matches "$pid" "$expected"; then
                echo "Saqr $label is already running (PID $pid)."
                echo "Use: just status  or  just stop"
                exit 1
            fi
            rm -f "$file"
        fi
    }

    refuse_duplicate "$api_pid_file" "saqr-api" "API"
    refuse_duplicate "$worker_pid_file" "saqr-worker" "worker"
    require_free_port 4310
    rm -f "$stop_file"

    api_pid=""
    worker_pid=""
    remove_owned_pid() {
        local file="$1" owner="$2"
        if [[ -n "$owner" && -f "$file" && "$(cat "$file")" == "$owner" ]]; then
            rm -f "$file"
        fi
    }
    cleanup() {
        trap - EXIT INT TERM HUP
        for pid in "$api_pid" "$worker_pid"; do
            if [[ -n "$pid" ]] && kill -0 "$pid" 2>/dev/null; then
                kill "$pid" 2>/dev/null || true
            fi
        done
        for pid in "$api_pid" "$worker_pid"; do
            if [[ -n "$pid" ]]; then
                wait "$pid" 2>/dev/null || true
            fi
        done
        remove_owned_pid "$api_pid_file" "$api_pid"
        remove_owned_pid "$worker_pid_file" "$worker_pid"
        remove_owned_pid "$stop_file" "$api_pid"
        echo "Saqr development services stopped."
    }
    trap cleanup EXIT INT TERM HUP

    (
        cd "$root"
        exec uv run --project "$root/backend" saqr-api
    ) &
    api_pid=$!
    printf '%s\n' "$api_pid" > "$api_pid_file"

    if [[ -z "$buyer_workspace" ]]; then
        (
            cd "$root"
            exec uv run --project "$root/backend" saqr-worker
        ) &
        worker_pid=$!
        printf '%s\n' "$worker_pid" > "$worker_pid_file"
    fi

    echo "Starting Saqr development workspace..."
    ready=0
    for _ in {1..40}; do
        if curl -fsS http://127.0.0.1:4310/api/health >/dev/null 2>&1; then
            echo "API health passed: http://127.0.0.1:4310/?view=desk"
            echo "Selected workspace started; research readiness is not checked."
            echo "Press Ctrl+C here, or run 'just stop' elsewhere."
            ready=1
            break
        fi
        if ! kill -0 "$api_pid" 2>/dev/null || { [[ -n "$worker_pid" ]] && ! kill -0 "$worker_pid" 2>/dev/null; }; then
            echo "Saqr failed to start. Review the process output above." >&2
            exit 1
        fi
        sleep 0.25
    done
    if [[ "$ready" -ne 1 ]]; then
        echo "Saqr API did not become healthy within 10 seconds." >&2
        exit 1
    fi

    while kill -0 "$api_pid" 2>/dev/null && { [[ -z "$worker_pid" ]] || kill -0 "$worker_pid" 2>/dev/null; }; do
        sleep 1
    done
    if [[ -f "$stop_file" ]]; then
        exit 0
    fi
    echo "A Saqr development process exited unexpectedly." >&2
    exit 1

# Stop only the Saqr processes recorded by `just dev`.
stop:
    #!/usr/bin/env bash
    set -Eeuo pipefail

    root="{{ justfile_directory() }}"
    run_dir="$root/var/run"
    stopped=0
    mkdir -p "$run_dir"
    api_pid="$(cat "$run_dir/api.pid" 2>/dev/null || true)"
    worker_pid="$(cat "$run_dir/worker.pid" 2>/dev/null || true)"
    printf '%s\n' "$api_pid" > "$run_dir/stop.requested"
    stopped_pids=()

    stop_recorded_process() {
        local file="$1"
        local expected="$2"
        local label="$3"
        [[ -f "$file" ]] || return 0

        local pid="$4" command
        if [[ "$pid" =~ ^[0-9]+$ ]] && kill -0 "$pid" 2>/dev/null; then
            command="$(ps -p "$pid" -o command= 2>/dev/null || true)"
            if [[ "$command" == *"$expected"* ]]; then
                kill "$pid"
                echo "Stopping Saqr $label (PID $pid)..."
                stopped=1
                stopped_pids+=("$pid")
            else
                echo "Ignored stale $label PID file; PID $pid belongs to another command."
            fi
        fi
        if [[ -f "$file" && "$(cat "$file")" == "$pid" ]]; then
            rm -f "$file"
        fi
    }

    stop_recorded_process "$run_dir/api.pid" "saqr-api" "API" "$api_pid"
    stop_recorded_process "$run_dir/worker.pid" "saqr-worker" "worker" "$worker_pid"
    for pid in "${stopped_pids[@]}"; do
        for _ in {1..40}; do
            kill -0 "$pid" 2>/dev/null || break
            sleep 0.25
        done
        if kill -0 "$pid" 2>/dev/null; then
            echo "Saqr process $pid has not exited; wait before restarting." >&2
            exit 1
        fi
    done

    if [[ "$stopped" -eq 0 ]]; then
        rm -f "$run_dir/stop.requested"
        echo "No Saqr services started by 'just dev' are running."
    fi

# Report the managed processes and API health without changing anything.
status:
    #!/usr/bin/env bash
    set -Eeuo pipefail

    root="{{ justfile_directory() }}"
    run_dir="$root/var/run"

    echo "Checkout: $root"
    branch="$(git -C "$root" branch --show-current)"
    revision="$(git -C "$root" rev-parse --short HEAD)"
    echo "Revision: ${branch:-detached} @ $revision"
    if [[ -n "${SAQR_LOCAL_BUYER_WORKSPACE:-}" ]]; then
        echo "Workspace: $SAQR_LOCAL_BUYER_WORKSPACE (confirmed local buyer store)"
        echo "Background workers: disabled for this workspace"
    else
        echo "Workspace: ${SAQR_DATABASE_PATH:-$root/var/saqr.db} (native store)"
    fi

    report() {
        local file="$1"
        local expected="$2"
        local label="$3"
        if [[ -f "$file" ]]; then
            local pid command
            pid="$(cat "$file")"
            command="$(ps -p "$pid" -o command= 2>/dev/null || true)"
            if [[ "$pid" =~ ^[0-9]+$ ]] && kill -0 "$pid" 2>/dev/null && [[ "$command" == *"$expected"* ]]; then
                echo "$label: running (PID $pid)"
                return
            fi
        fi
        echo "$label: stopped"
    }

    report "$run_dir/api.pid" "saqr-api" "API"
    report "$run_dir/worker.pid" "saqr-worker" "Worker"
    if curl -fsS http://127.0.0.1:4310/api/health >/dev/null 2>&1; then
        echo "Health: responding at http://127.0.0.1:4310/api/health"
    else
        echo "Health: unavailable"
    fi
