export function workingLimitsPanel(forms) {
  const trigger = {isConnected:true, setAttribute(){}, focus(){}};
  const nav = {inert:false};
  const viewport = {dataset:{}, scrollTop:17, append(editor){this.editor=editor;}};
  const layout = {querySelectorAll:forms};
  const pane = {
    querySelector(selector) {
      return {'.sheet-viewport':viewport, '.sheet-navigation':nav, '[data-goal-action="limits"]':trigger}[selector] || null;
    },
    closest:selector=>selector === '.unified-chat-layout' ? layout : null,
  };
  return {pane, viewport, nav};
}
