// Producción: Vercel reescribe /api hacia el backend en Render.
// Así el navegador ve el mismo origen y no hay problemas de CORS.
export const environment = {
  production: true,
  apiUrl: '/api'
};
