// Optional npm entry point. The Python server also starts directly with python run.py.
const fs = require('node:fs');
const {spawn} = require('node:child_process');
const local = process.platform === 'win32' ? '.venv/Scripts/python.exe' : '.venv/bin/python';
const python = process.env.DRIVER_PYTHON || (fs.existsSync(local) ? local : 'python');
const portArg = process.argv.indexOf('--port');
const hostArg = process.argv.indexOf('--host');
const port = process.env.PORT || (portArg >= 0 && process.argv[portArg + 1]) || '8000';
const host = (hostArg >= 0 && process.argv[hostArg + 1]) || process.env.HOST || '127.0.0.1';
const child = spawn(python, ['run.py','--host',host,'--port',port], {stdio:'inherit'});
for (const s of ['SIGTERM','SIGINT']) process.on(s,()=>child.kill(s));
child.on('exit', code=>process.exit(code || 0));
