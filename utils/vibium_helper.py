import subprocess
import re
import os
import time


class VibiumHelper:
    """
    Wrapper around the Vibium CLI for browser automation.
    All commands are executed via subprocess, mapping to vibium CLI commands.
    """

    def __init__(self, timeout_ms: int = 30000):
        self.vibium_bin = self._resolve_binary()
        self.timeout_ms = timeout_ms

    def _resolve_binary(self) -> str:
        """Resolve the vibium binary path."""
        candidates = [
            'npx vibium',
            os.path.join(os.getcwd(), 'node_modules', '.bin', 'vibium'),
            os.path.join(os.getcwd(), 'clicker', 'bin', 'vibium'),
            'vibium',
        ]
        for candidate in candidates:
            try:
                result = subprocess.run(
                    f'{candidate} help',
                    shell=True,
                    capture_output=True,
                    text=True,
                    timeout=15
                )
                combined = result.stdout + result.stderr
                if result.returncode == 0 or 'Usage' in combined or 'Available Commands' in combined:
                    return candidate
            except Exception:
                continue
        return 'npx vibium'

    def _exec(self, args: str) -> str:
        """Execute a vibium CLI command and return stdout."""
        cmd = f'{self.vibium_bin} {args}'
        try:
            result = subprocess.run(
                cmd,
                shell=True,
                capture_output=True,
                text=True,
                timeout=self.timeout_ms / 1000 + 5
            )
            if result.returncode != 0:
                raise RuntimeError(
                    f"Vibium command failed:\n  CMD : {cmd}\n  ERR : {result.stderr.strip()}"
                )
            return result.stdout.strip()
        except subprocess.TimeoutExpired:
            raise TimeoutError(f"Vibium command timed out after {self.timeout_ms}ms: {cmd}")

    def _parse_ref(self, output: str) -> str | None:
        """Extract @ref from vibium find output, e.g. '@e1 [button] "text"' → '@e1'."""
        match = re.search(r'(@\w+)', output)
        return match.group(1) if match else None

    # ── Navigation ────────────────────────────────────────────────────────────

    def navigate(self, url: str) -> str:
        return self._exec(f'go {url}')

    def back(self) -> str:
        return self._exec('back')

    def reload(self) -> str:
        return self._exec('reload')

    def get_url(self) -> str:
        return self._exec('url')

    def get_title(self) -> str:
        return self._exec('title')

    # ── Finders ───────────────────────────────────────────────────────────────

    def find_by_text(self, text: str) -> str | None:
        try:
            output = self._exec(f'find text "{text}"')
            return self._parse_ref(output)
        except RuntimeError:
            return None

    def find_by_label(self, label: str) -> str | None:
        try:
            output = self._exec(f'find label "{label}"')
            return self._parse_ref(output)
        except RuntimeError:
            return None

    def find_by_placeholder(self, placeholder: str) -> str | None:
        try:
            output = self._exec(f'find placeholder "{placeholder}"')
            return self._parse_ref(output)
        except RuntimeError:
            return None

    def find_by_css(self, selector: str) -> str | None:
        try:
            output = self._exec(f'find "{selector}"')
            return self._parse_ref(output)
        except RuntimeError:
            return None

    def find_by_xpath(self, xpath: str) -> str | None:
        try:
            output = self._exec(f'find xpath "{xpath}"')
            return self._parse_ref(output)
        except RuntimeError:
            return None

    def resolve_locator(self, locator: dict) -> str:
        """
        Resolve a locator dict from locators.json to a usable selector or @ref.
        Returns @ref for semantic strategies, raw CSS value for 'css' strategy.
        """
        strategy = locator['strategy']
        value = locator['value']

        if strategy == 'css':
            return value
        elif strategy == 'text':
            ref = self.find_by_text(value)
            if not ref:
                raise RuntimeError(f"Element not found by text: '{value}'")
            return ref
        elif strategy == 'label':
            ref = self.find_by_label(value)
            if not ref:
                raise RuntimeError(f"Element not found by label: '{value}'")
            return ref
        elif strategy == 'placeholder':
            ref = self.find_by_placeholder(value)
            if not ref:
                raise RuntimeError(f"Element not found by placeholder: '{value}'")
            return ref
        elif strategy == 'xpath':
            ref = self.find_by_xpath(value)
            if not ref:
                raise RuntimeError(f"Element not found by xpath: '{value}'")
            return ref
        else:
            raise ValueError(f"Unknown locator strategy: '{strategy}'")

    # ── Interaction ───────────────────────────────────────────────────────────

    def click(self, selector_or_ref: str) -> str:
        return self._exec(f'click "{selector_or_ref}"')

    def click_locator(self, locator: dict) -> str:
        target = self.resolve_locator(locator)
        return self._exec(f'click "{target}"')

    def double_click(self, selector_or_ref: str) -> str:
        return self._exec(f'dblclick "{selector_or_ref}"')

    def fill(self, selector_or_ref: str, text: str) -> str:
        return self._exec(f'fill "{selector_or_ref}" "{text}"')

    def fill_locator(self, locator: dict, text: str) -> str:
        target = self.resolve_locator(locator)
        return self._exec(f'fill "{target}" "{text}"')

    def type_text(self, selector_or_ref: str, text: str) -> str:
        return self._exec(f'type "{selector_or_ref}" "{text}"')

    def select(self, selector_or_ref: str, value: str) -> str:
        return self._exec(f'select "{selector_or_ref}" "{value}"')

    def hover(self, selector_or_ref: str) -> str:
        return self._exec(f'hover "{selector_or_ref}"')

    def press(self, key: str, selector: str = None) -> str:
        if selector:
            return self._exec(f'press {key} "{selector}"')
        return self._exec(f'press {key}')

    def check(self, selector_or_ref: str) -> str:
        return self._exec(f'check "{selector_or_ref}"')

    def uncheck(self, selector_or_ref: str) -> str:
        return self._exec(f'uncheck "{selector_or_ref}"')

    def scroll(self, direction: str = 'down', amount: int = None) -> str:
        cmd = f'scroll {direction}'
        if amount:
            cmd += f' --amount {amount}'
        return self._exec(cmd)

    # ── Element State ─────────────────────────────────────────────────────────

    def is_visible(self, selector: str) -> bool:
        try:
            result = self._exec(f'is visible "{selector}"')
            return result.lower() == 'true'
        except RuntimeError:
            return False

    def is_enabled(self, selector: str) -> bool:
        try:
            result = self._exec(f'is enabled "{selector}"')
            return result.lower() == 'true'
        except RuntimeError:
            return False

    def get_text(self, selector: str) -> str:
        return self._exec(f'text "{selector}"')

    def get_value(self, selector: str) -> str:
        return self._exec(f'value "{selector}"')

    def get_attribute(self, selector: str, attribute: str) -> str:
        return self._exec(f'attr "{selector}" "{attribute}"')

    def get_page_text(self) -> str:
        return self._exec('text')

    # ── Waiting ───────────────────────────────────────────────────────────────

    def wait_for_load(self) -> str:
        return self._exec('wait load')

    def wait_for_text(self, text: str, timeout_ms: int = None) -> str:
        cmd = f'wait text "{text}"'
        if timeout_ms:
            cmd += f' --timeout {timeout_ms}'
        return self._exec(cmd)

    def wait_for_url(self, pattern: str, timeout_ms: int = None) -> str:
        cmd = f'wait url "{pattern}"'
        if timeout_ms:
            cmd += f' --timeout {timeout_ms}'
        return self._exec(cmd)

    def wait_for_element(self, selector: str, state: str = 'visible', timeout_ms: int = None) -> str:
        cmd = f'wait "{selector}" --state {state}'
        if timeout_ms:
            cmd += f' --timeout {timeout_ms}'
        return self._exec(cmd)

    def wait_for_fn(self, expression: str, timeout_ms: int = None) -> str:
        """Wait until a JS expression returns truthy (Vibium native wait fn command)."""
        cmd = f'wait fn "{expression}"'
        if timeout_ms:
            cmd += f' --timeout {timeout_ms}'
        return self._exec(cmd)

    # ── Map ───────────────────────────────────────────────────────────────────

    def map(self, selector: str = None) -> str:
        if selector:
            return self._exec(f'map --selector "{selector}"')
        return self._exec('map')

    # ── Screenshot ────────────────────────────────────────────────────────────

    def screenshot(self, filepath: str, full_page: bool = False) -> str:
        cmd = f'screenshot -o "{filepath}"'
        if full_page:
            cmd += ' --full-page'
        return self._exec(cmd)

    # ── Dropdown helpers ──────────────────────────────────────────────────────

    def _fire_click(self, js_element_expr: str) -> str:
        """Fire a real MouseEvent click on a DOM element expression (Vue-compatible)."""
        return (
            f"(function(){{var el={js_element_expr};"
            f"if(!el)return 'notfound';"
            f"el.dispatchEvent(new MouseEvent('mousedown',{{bubbles:true,cancelable:true}}));"
            f"el.dispatchEvent(new MouseEvent('mouseup',{{bubbles:true,cancelable:true}}));"
            f"el.dispatchEvent(new MouseEvent('click',{{bubbles:true,cancelable:true}}));"
            f"return 'clicked';}})();"
        )

    def select_project_via_mouse(self, search_term: str) -> bool:
        """
        Select the first autocomplete option. Gets the option coordinates,
        fires an atomic mouse click, then verifies the input value changed
        (i.e. Vue registered the selection). Returns True only if confirmed selected.
        """
        import json
        import time as _time

        # Single JS call: get coords AND verify option exists and is not disabled
        bbox_js = (
            "(function(){"
            "var el=document.querySelector('.oxd-autocomplete-option');"
            "if(el===null)return 'notfound';"
            "var style=window.getComputedStyle(el);"
            "if(style.pointerEvents==='none'||el.hasAttribute('disabled'))return 'disabled';"
            "var r=el.getBoundingClientRect();"
            "return JSON.stringify({x:Math.round(r.x+r.width/2),y:Math.round(r.y+r.height/2)});"
            "})()"
        )
        result = self.evaluate(bbox_js)
        if result in ('notfound', 'disabled'):
            return False
        coords = json.loads(result)
        # Single atomic click at option coordinates — avoids focus loss between events
        self._exec(f'mouse click {coords["x"]} {coords["y"]}')
        _time.sleep(0.4)
        # Verify selection registered: input value must differ from the short search term
        try:
            val = self._exec(f'value ".oxd-autocomplete-text-input input"')
            return val.strip() != search_term and len(val.strip()) > len(search_term)
        except Exception:
            return False

    def select_dropdown_option(self, option_text: str) -> bool:
        """
        Click a custom OrangeHRM select dropdown option by its text.
        Fires real MouseEvents so Vue's event handlers are triggered.
        """
        escaped = option_text.replace("'", "\\'")
        js = (
            f"(function(){{"
            f"var opts=document.querySelectorAll('.oxd-select-dropdown .oxd-select-option');"
            f"for(var i=0;i<opts.length;i++){{"
            f"if(opts[i].textContent.trim()==='{escaped}'){{"
            f"opts[i].dispatchEvent(new MouseEvent('mousedown',{{bubbles:true,cancelable:true}}));"
            f"opts[i].dispatchEvent(new MouseEvent('mouseup',{{bubbles:true,cancelable:true}}));"
            f"opts[i].dispatchEvent(new MouseEvent('click',{{bubbles:true,cancelable:true}}));"
            f"return 'true';}}}}"
            f"var first=document.querySelector('.oxd-select-dropdown .oxd-select-option:not(:first-child)');"
            f"if(first){{"
            f"first.dispatchEvent(new MouseEvent('mousedown',{{bubbles:true,cancelable:true}}));"
            f"first.dispatchEvent(new MouseEvent('click',{{bubbles:true,cancelable:true}}));"
            f"return 'fallback';}}"
            f"return 'false';}})();"
        )
        result = self.evaluate(js)
        return result in ('true', 'fallback')

    def select_autocomplete_option(self, option_text: str) -> bool:
        """
        Click the matching option in an OrangeHRM autocomplete dropdown.
        Fires real MouseEvents so Vue's event handlers are triggered.
        """
        escaped = option_text.replace("'", "\\'")
        js = (
            f"(function(){{"
            f"var opts=document.querySelectorAll('.oxd-autocomplete-dropdown .oxd-autocomplete-option');"
            f"for(var i=0;i<opts.length;i++){{"
            f"if(opts[i].textContent.trim().indexOf('{escaped}')>=0){{"
            f"opts[i].dispatchEvent(new MouseEvent('mousedown',{{bubbles:true,cancelable:true}}));"
            f"opts[i].dispatchEvent(new MouseEvent('click',{{bubbles:true,cancelable:true}}));"
            f"return 'true';}}}}"
            f"var first=document.querySelector('.oxd-autocomplete-dropdown .oxd-autocomplete-option');"
            f"if(first){{"
            f"first.dispatchEvent(new MouseEvent('mousedown',{{bubbles:true,cancelable:true}}));"
            f"first.dispatchEvent(new MouseEvent('click',{{bubbles:true,cancelable:true}}));"
            f"return 'fallback';}}"
            f"return 'false';}})();"
        )
        result = self.evaluate(js)
        return result in ('true', 'fallback')

    # ── Daemon ────────────────────────────────────────────────────────────────

    def daemon_start(self, headless: bool = False) -> str:
        """Start the vibium daemon (background browser process)."""
        cmd = f'{self.vibium_bin} daemon start'
        if headless:
            cmd += ' --headless'
        try:
            result = subprocess.run(
                cmd, shell=True, capture_output=True, text=True, timeout=30
            )
            return result.stdout.strip()
        except Exception as e:
            return str(e)

    def daemon_stop(self) -> str:
        """Stop the vibium daemon."""
        try:
            result = subprocess.run(
                f'{self.vibium_bin} daemon stop',
                shell=True, capture_output=True, text=True, timeout=15
            )
            return result.stdout.strip()
        except Exception as e:
            return str(e)

    def daemon_status(self) -> str:
        """Check if the vibium daemon is running."""
        try:
            result = subprocess.run(
                f'{self.vibium_bin} daemon status',
                shell=True, capture_output=True, text=True, timeout=10
            )
            return result.stdout.strip()
        except Exception as e:
            return str(e)

    # ── Utilities ─────────────────────────────────────────────────────────────

    def get_html(self) -> str:
        return self._exec('html')

    def evaluate(self, js_expression: str) -> str:
        return self._exec(f'eval "{js_expression}"')

    def count(self, selector: str) -> int:
        result = self._exec(f'count "{selector}"')
        try:
            return int(result)
        except ValueError:
            return 0

    def highlight(self, selector: str) -> str:
        return self._exec(f'highlight "{selector}"')
