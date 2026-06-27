const vscode = require('vscode');
function activate(context) {
  const disposable = vscode.commands.registerCommand('reflectiveAgent.openDashboard', () => {
    vscode.env.openExternal(vscode.Uri.parse('http://localhost:8000/dashboard'));
  });
  context.subscriptions.push(disposable);
}
function deactivate() {}
module.exports = { activate, deactivate };
