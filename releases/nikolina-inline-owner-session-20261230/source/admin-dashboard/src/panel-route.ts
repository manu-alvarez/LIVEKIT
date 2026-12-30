// The management prefix MUST remain inside the existing Cloudflare Access app.
// Route detection only controls rendering; it is not an authentication mechanism.
export const PUBLIC_BASE = '/app/admin-dashboard';
export const MANAGEMENT_BASE = '/operaciones/admin-dashboard';
const PANEL_ROUTES = ['/', '/reservations', '/tables', '/menu', '/calls', '/settings'] as const;
export function isManagementPath(pathname: string): boolean {
    return pathname === MANAGEMENT_BASE || pathname.startsWith(MANAGEMENT_BASE + '/');
}
export function safePanelPath(value: string): string {
    return (PANEL_ROUTES as readonly string[]).includes(value) ? value : '/';
}
export function panelBasename(pathname: string): string {
    return isManagementPath(pathname) ? MANAGEMENT_BASE : PUBLIC_BASE;
}
export function managementHref(route: string): string { return MANAGEMENT_BASE + safePanelPath(route); }

// Public and management prefixes use independent router mounts; fail closed outside management.
export let inlineOwner = false;
export let publicMode = !isManagementPath(window.location.pathname);
export function setInlineOwner(value:boolean) {
    inlineOwner=value&&!isManagementPath(window.location.pathname);
    publicMode=!isManagementPath(window.location.pathname)&&!inlineOwner;
}
