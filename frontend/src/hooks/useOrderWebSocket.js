import { useEffect, useRef } from 'react';
import { toast } from 'react-toastify';

/**
 * Opens a JWT-authenticated WebSocket to Django Channels.
 * ws://localhost:8000/ws/orders/?token=<jwt>
 *
 * @param {boolean} enabled - Only connect when user is logged in
 */
export function useOrderWebSocket(enabled = false) {
    const wsRef = useRef(null);

    useEffect(() => {
        if (!enabled) return;

        const token = localStorage.getItem('access_token');
        if (!token) return;

        const wsUrl = `ws://localhost:8000/ws/orders/?token=${token}`;
        const ws = new WebSocket(wsUrl);
        wsRef.current = ws;

        ws.onopen = () => {
            console.log('[WS] Connected to order updates channel');
        };

        ws.onmessage = (e) => {
            try {
                const data = JSON.parse(e.data);
                toast.info(`📦 Order update: ${data.message}`, {
                    position: 'bottom-right',
                    autoClose: 5000,
                });
            } catch {
                console.warn('[WS] Unparseable message', e.data);
            }
        };

        ws.onerror = (err) => {
            console.error('[WS] WebSocket error', err);
        };

        ws.onclose = (e) => {
            if (e.code === 4003) {
                console.warn('[WS] Closed — unauthorized (4003). JWT may be expired.');
            }
        };

        return () => {
            ws.close();
        };
    }, [enabled]);

    return wsRef;
}
