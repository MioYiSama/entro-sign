<script lang="ts">
  import type { Circle, CircleMarker, Map as LeafletMap } from "leaflet";
  import { onMount } from "svelte";

  let {
    lat = $bindable(),
    lng = $bindable(),
    radius,
  }: { lat: number; lng: number; radius: number } = $props();

  let el: HTMLDivElement;
  let map: LeafletMap | undefined;
  let marker: CircleMarker | undefined;
  let circle: Circle | undefined;

  onMount(() => {
    let disposed = false;
    void (async () => {
      const [{ default: L }] = await Promise.all([
        import("leaflet"),
        import("leaflet/dist/leaflet.css"),
      ]);
      if (disposed) return;
      map = L.map(el, { zoomControl: false, attributionControl: true }).setView([lat, lng], 17);
      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 19,
        attribution: "&copy; OpenStreetMap",
      }).addTo(map);
      L.control.zoom({ position: "bottomright" }).addTo(map);
      circle = L.circle([lat, lng], {
        radius,
        color: "#0075de",
        weight: 1,
        fillOpacity: 0.12,
      }).addTo(map);
      marker = L.circleMarker([lat, lng], {
        radius: 7,
        color: "#fff",
        weight: 2,
        fillColor: "#0075de",
        fillOpacity: 1,
      }).addTo(map);
      map.on("click", (e) => {
        lat = e.latlng.lat;
        lng = e.latlng.lng;
      });
    })();
    return () => {
      disposed = true;
      map?.remove();
      map = undefined;
    };
  });

  $effect(() => {
    const p: [number, number] = [lat, lng];
    marker?.setLatLng(p);
    circle?.setLatLng(p);
    if (map && !map.getBounds().contains(p)) map.panTo(p);
  });

  $effect(() => {
    const r = radius; // read first: optional chaining would skip tracking before the map loads
    circle?.setRadius(r);
  });
</script>

<div class="map" bind:this={el}></div>

<style>
  .map {
    height: 320px;
    border-radius: var(--r-lg);
    border: 1px solid var(--hairline);
    overflow: hidden;
    z-index: 0;
  }
</style>
