param(
    [Parameter(Mandatory = $true)][string]$Python,
    [Parameter(Mandatory = $true)][string]$WorkingDirectory,
    [Parameter(Mandatory = $true)][string]$EvidenceRoot,
    [Parameter(Mandatory = $true)][string]$LogName,
    [Parameter(Mandatory = $true)][string]$TargetCommit,
    [Parameter(Mandatory = $true)][string[]]$Arguments
)
$ErrorActionPreference = "Stop"
$account = $env:INSPECTOR_ACCOUNT
$password = $env:INSPECTOR_PASSWORD
$tempRoot = $env:INSPECTOR_TEMP
if ([string]::IsNullOrWhiteSpace($account) -or [string]::IsNullOrWhiteSpace($password) -or [string]::IsNullOrWhiteSpace($tempRoot)) { throw "Inspector credentials/environment missing" }
if (-not (Test-Path $Python) -or -not (Test-Path $WorkingDirectory) -or -not (Test-Path $EvidenceRoot)) { throw "Required path missing" }

$stdoutPath = Join-Path $EvidenceRoot $LogName
$stderrPath = Join-Path $EvidenceRoot "$LogName.stderr.txt"
$exitPath = Join-Path $EvidenceRoot "$LogName.exit-code.txt"
$launcherPath = Join-Path $tempRoot "guardian-inspector-launch.py"
$configPath = Join-Path $tempRoot "guardian-inspector-launch.json"
$innerStdout = Join-Path $EvidenceRoot "$LogName.stdout"
$innerStderr = Join-Path $EvidenceRoot "$LogName.stderr"
$innerExit = Join-Path $EvidenceRoot "$LogName.exit"
$profilePath = Join-Path $env:SystemDrive "Users\$account"

$securePassword = ConvertTo-SecureString $password -AsPlainText -Force
$credential = [System.Management.Automation.PSCredential]::new("$env:COMPUTERNAME\$account", $securePassword)

$originalEnvironment = [Environment]::GetEnvironmentVariables("Process")
try {
    foreach ($key in @($originalEnvironment.Keys)) {
        [Environment]::SetEnvironmentVariable([string]$key, $null, "Process")
    }
    $minimal = @{
        SystemRoot = $env:SystemRoot
        WINDIR = $env:SystemRoot
        COMSPEC = "$env:SystemRoot\System32\cmd.exe"
        PATHEXT = ".COM;.EXE;.BAT;.CMD"
        PATH = "$(Split-Path -Parent $Python);$env:SystemRoot\System32;$env:SystemRoot"
        USERNAME = $account
        USERDOMAIN = $env:COMPUTERNAME
        USERPROFILE = $profilePath
        HOME = $profilePath
        HOMEDRIVE = $env:SystemDrive
        HOMEPATH = "\Users\$account"
        APPDATA = (Join-Path $profilePath "AppData\Roaming")
        LOCALAPPDATA = (Join-Path $profilePath "AppData\Local")
        TEMP = $tempRoot
        TMP = $tempRoot
        PYTHONUTF8 = "1"
        PYTHONIOENCODING = "utf-8"
        PYTHONDONTWRITEBYTECODE = "1"
        GITHUB_SHA = $TargetCommit
        INSPECTOR_SID = $env:INSPECTOR_SID
        INSPECTOR_RUNNER_SID = $env:INSPECTOR_RUNNER_SID
        RUNNER_OS = "Windows"
        PROCESSOR_ARCHITECTURE = $env:PROCESSOR_ARCHITECTURE
        PROCESSOR_ARCHITEW6432 = $env:PROCESSOR_ARCHITEW6432
    }
    foreach ($entry in $minimal.GetEnumerator()) {
        [Environment]::SetEnvironmentVariable($entry.Key, [string]$entry.Value, "Process")
    }

    # Pre-create runner-owned evidence files in EvidenceRoot. Start-Process opens
    # these files before switching credentials, so the Inspector can write them
    # while the runner retains read access for post-run diagnostics.
    foreach ($path in @($stdoutPath, $stderrPath, $innerStdout, $innerStderr)) {
        New-Item -ItemType File -Force -Path $path | Out-Null
    }

    $argumentList = @($Arguments | ForEach-Object {
        $value = [string]$_
        if ($value -match '[\s"]') {
            '"' + $value.Replace('"', '\"') + '"'
        } else {
            $value
        }
    })
    $process = Start-Process -FilePath $Python -Credential $credential -LoadUserProfile -WorkingDirectory $WorkingDirectory -ArgumentList $argumentList -RedirectStandardOutput $innerStdout -RedirectStandardError $innerStderr -Environment $minimal -Wait -PassThru
    $innerCode = [int]$process.ExitCode
    Set-Content -Path $exitPath -Value ([string]$innerCode) -Encoding ascii
    Write-Output "Inspector account: $account"
    Write-Output "Inspector process exit: $innerCode"
    if ($innerCode -ne 0) { exit $innerCode }
}
finally {
    foreach ($key in @([Environment]::GetEnvironmentVariables("Process").Keys)) {
        [Environment]::SetEnvironmentVariable([string]$key, $null, "Process")
    }
    foreach ($entry in $originalEnvironment.GetEnumerator()) {
        [Environment]::SetEnvironmentVariable([string]$entry.Key, [string]$entry.Value, "Process")
    }
}
