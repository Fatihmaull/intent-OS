"use client";

import { useCallback, useEffect, useRef, useState } from "react";
import { HugeiconsIcon, type IconSvgElement } from "@hugeicons/react";
import {
  Add01Icon,
  ArrowDown01Icon,
  ArrowRight01Icon,
  BookOpen01Icon,
  Building03Icon,
  Cancel01Icon,
  CommandIcon,
  DeliveryTruck01Icon,
  FileExclamationPointIcon,
  GridViewIcon,
  Logout03Icon,
  Menu01Icon,
  MoreHorizontalIcon,
  BellIcon,
  Search01Icon,
  Settings01Icon,
  UserAdd01Icon,
} from "@hugeicons/core-free-icons";
import {
  Collapsible,
  CollapsiblePanel,
  CollapsibleTrigger,
} from "@ui-sdk/react/collapsible";
import {
  Dialog,
  DialogBackdrop,
  DialogContent,
  DialogTrigger,
} from "@ui-sdk/react/dialog";
import { Menu, MenuContent, MenuItem, MenuTrigger } from "@ui-sdk/react/menu";

const cx = (...c: (string | false | null | undefined)[]) =>
  c.filter(Boolean).join(" ");

function useScrollFade<T extends HTMLElement>() {
  const ref = useRef<T>(null);
  const [edges, setEdges] = useState({ start: false, end: false });

  const update = useCallback(() => {
    const el = ref.current;
    if (!el) return;
    const { scrollTop, scrollHeight, clientHeight } = el;
    setEdges({
      start: scrollTop > 1,
      end: Math.ceil(scrollTop + clientHeight) < scrollHeight - 1,
    });
  }, []);

  useEffect(() => {
    update();
    const el = ref.current;
    const view = el?.ownerDocument.defaultView;
    if (!el || !view?.ResizeObserver) return;
    const observer = new view.ResizeObserver(update);
    observer.observe(el);
    return () => observer.disconnect();
  }, [update]);

  return { ref, edges, onScroll: update };
}

const canvas = "bg-white dark:bg-neutral-950";
const pageFog = "bg-neutral-50 dark:bg-neutral-950";
const backdrop = "bg-neutral-900/25 dark:bg-neutral-950/60";
const brandMark =
  "inline-flex shrink-0 items-center justify-center overflow-hidden rounded-[var(--rb-r-sm,6px)] bg-[var(--rb-accent,oklch(20.5%_0_0))] text-[var(--rb-accent-fg,oklch(100%_0_0))] select-none dark:bg-[var(--rb-accent,oklch(100%_0_0))] dark:text-[var(--rb-accent-fg,oklch(20.5%_0_0))]";
const text1 = "text-neutral-900 dark:text-neutral-100";
const text2 = "text-neutral-900/80 dark:text-neutral-100/80";
const text3 = "text-neutral-900/66 dark:text-neutral-100/66";
const ruleTop = "border-t border-neutral-900/8 dark:border-neutral-100/8";
const overlayShadow =
  "shadow-[0_12px_24px_-12px_rgb(0_0_0/0.2)] dark:shadow-[0_12px_24px_-12px_rgb(0_0_0/0.6)]";
const typeLabel = "text-[14px]/[16px] font-[450]";
const typeBodySm = "text-[13px]/[18px] font-normal";
const typeCaption = "text-[12px]/[16px] font-normal tabular-nums";
const typeCodeSm = "font-mono text-[12px]/[16px] tabular-nums";
const primaryButton =
  "relative inline-flex shrink-0 cursor-pointer items-center justify-center whitespace-nowrap select-none transition-[color,background-color,border-color,box-shadow,outline-color,scale,filter] duration-[120ms] ease-[cubic-bezier(0.2,0,0,1)] active:scale-[0.98] active:duration-[60ms] motion-reduce:active:scale-100 disabled:cursor-not-allowed aria-busy:cursor-progress focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--rb-accent,oklch(20.5%_0_0))] dark:focus-visible:outline-[var(--rb-accent,oklch(100%_0_0))] bg-[linear-gradient(180deg,color-mix(in_oklab,var(--rb-accent,oklch(20.5%_0_0))_84%,white),color-mix(in_oklab,var(--rb-accent,oklch(20.5%_0_0))_94%,black))] text-[var(--rb-accent-fg,oklch(100%_0_0))] shadow-[inset_0_2px_0_-1px_rgb(255_255_255/0.2),inset_0_-2px_0_-1px_rgb(0_0_0/0.3),inset_0_0_0_1px_color-mix(in_oklab,var(--rb-accent,oklch(20.5%_0_0))_88%,black),0_1px_1px_rgb(0_0_0/0.22),0_2px_5px_-2px_rgb(0_0_0/0.3)] hover:not-disabled:brightness-110 active:shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--rb-accent,oklch(20.5%_0_0))_88%,black),inset_0_1px_2px_rgb(0_0_0/0.42)] disabled:opacity-40 disabled:shadow-none dark:bg-[linear-gradient(180deg,color-mix(in_oklab,var(--rb-accent,oklch(100%_0_0))_84%,white),color-mix(in_oklab,var(--rb-accent,oklch(100%_0_0))_94%,black))] dark:text-[var(--rb-accent-fg,oklch(20.5%_0_0))] dark:shadow-[inset_0_2px_0_-1px_rgb(255_255_255/0.2),inset_0_-2px_0_-1px_rgb(0_0_0/0.3),inset_0_0_0_1px_color-mix(in_oklab,var(--rb-accent,oklch(100%_0_0))_88%,black),0_1px_1px_rgb(0_0_0/0.66),0_2px_5px_-2px_rgb(0_0_0/0.9)] dark:active:shadow-[inset_0_0_0_1px_color-mix(in_oklab,var(--rb-accent,oklch(100%_0_0))_88%,black),inset_0_1px_2px_rgb(0_0_0/0.42)] dark:disabled:shadow-none";
const ghostButton =
  "relative inline-flex shrink-0 cursor-pointer items-center justify-center whitespace-nowrap select-none transition-[color,background-color,border-color,box-shadow,outline-color,scale,filter] duration-[120ms] ease-[cubic-bezier(0.2,0,0,1)] active:scale-[0.98] active:duration-[60ms] motion-reduce:active:scale-100 disabled:cursor-not-allowed aria-busy:cursor-progress focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--rb-accent,oklch(20.5%_0_0))] dark:focus-visible:outline-[var(--rb-accent,oklch(100%_0_0))] bg-transparent text-neutral-900 hover:not-disabled:bg-neutral-900/5 active:bg-neutral-900/8 aria-pressed:bg-neutral-900/9 disabled:text-neutral-900/40 dark:text-neutral-100 dark:hover:not-disabled:bg-neutral-100/5 dark:active:bg-neutral-100/8 dark:aria-pressed:bg-neutral-100/9 dark:disabled:text-neutral-100/40";
const ghostButtonMuted =
  "relative inline-flex shrink-0 cursor-pointer items-center justify-center whitespace-nowrap select-none transition-[color,background-color,border-color,box-shadow,outline-color,scale,filter] duration-[120ms] ease-[cubic-bezier(0.2,0,0,1)] active:scale-[0.98] active:duration-[60ms] motion-reduce:active:scale-100 disabled:cursor-not-allowed aria-busy:cursor-progress focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--rb-accent,oklch(20.5%_0_0))] dark:focus-visible:outline-[var(--rb-accent,oklch(100%_0_0))] bg-transparent text-neutral-900/80 hover:not-disabled:bg-neutral-900/5 hover:not-disabled:text-neutral-900 active:bg-neutral-900/8 aria-expanded:bg-neutral-900/5 aria-expanded:text-neutral-900 disabled:text-neutral-900/40 dark:text-neutral-100/80 dark:hover:not-disabled:bg-neutral-100/5 dark:hover:not-disabled:text-neutral-100 dark:active:bg-neutral-100/8 dark:aria-expanded:bg-neutral-100/5 dark:aria-expanded:text-neutral-100 dark:disabled:text-neutral-100/40";
const buttonMd =
  "h-8 gap-2 rounded-[var(--rb-r-sm,6px)] px-4 text-[14px]/[16px] font-[450]";
const buttonLg =
  "h-11 gap-2 rounded-[var(--rb-r-sm,6px)] px-5 text-[16px]/[20px] font-[450] tracking-[-0.01em]";
const iconButtonMd = "size-8 rounded-[var(--rb-r-sm,6px)]";
const inputBox =
  "relative flex w-full min-w-0 cursor-text items-center rounded-[var(--rb-r-sm,6px)] data-concentric:rounded-[var(--rb-r-lg,10px)] border border-neutral-900/12 bg-white text-[14px]/[16px] font-[450] text-neutral-900 shadow-[0_1px_2px_-1px_rgb(0_0_0/0.12)] transition-[border-color,box-shadow,background-color] duration-[120ms] ease-[cubic-bezier(0.2,0,0,1)] hover:not-focus-within:not-has-[[aria-invalid=true]]:not-has-[input:disabled]:border-neutral-900/32 focus-within:border-[var(--rb-accent,oklch(20.5%_0_0))] focus-within:ring-3 focus-within:ring-neutral-900/8 has-[[aria-invalid=true]]:border-[oklch(60%_0.236_26)] has-[input:disabled]:cursor-not-allowed has-[input:disabled]:border-neutral-900/8 has-[input:disabled]:text-neutral-900/40 has-[input:disabled]:shadow-none has-[input[readonly]]:cursor-default has-[input[readonly]]:border-transparent has-[input[readonly]]:bg-neutral-900/5 has-[input[readonly]]:shadow-none dark:border-neutral-100/14 dark:bg-neutral-900 dark:text-neutral-100 dark:shadow-[0_1px_2px_-1px_rgb(0_0_0/0.36)] dark:hover:not-focus-within:not-has-[[aria-invalid=true]]:not-has-[input:disabled]:border-neutral-100/32 dark:focus-within:border-[var(--rb-accent,oklch(100%_0_0))] dark:focus-within:ring-neutral-100/8 dark:has-[[aria-invalid=true]]:border-[oklch(65.2%_0.219_26)] dark:has-[input:disabled]:border-neutral-100/8 dark:has-[input:disabled]:text-neutral-100/40 dark:has-[input[readonly]]:bg-neutral-100/5";
const fieldMd = "h-8";
const inputControl =
  "h-full w-full min-w-0 flex-1 bg-transparent px-3 outline-none [[data-affix]+&]:ps-2 [&:has(+[data-affix])]:pe-2 placeholder:text-neutral-900/66 disabled:cursor-not-allowed disabled:placeholder:text-neutral-900/40 dark:placeholder:text-neutral-100/66 dark:disabled:placeholder:text-neutral-100/40 dark:[color-scheme:dark]";
const inputAffix =
  "flex shrink-0 items-center gap-2 text-[14px]/[16px] text-neutral-900/66 dark:text-neutral-100/66 select-none first:ps-3 last:pe-3 has-[button:not([role=checkbox])]:first:ps-1 has-[button:not([role=checkbox])]:last:pe-1";
const statusWord =
  "inline-flex items-start gap-1.5 text-[14px]/[16px] font-[450] tabular-nums";
const statusWordSm =
  "inline-flex items-start gap-1 text-[13px]/[18px] font-[450] tabular-nums";
const statusQueued = "text-neutral-900 dark:text-neutral-100";
const statusRunning = "text-neutral-900 dark:text-neutral-100";
const statusOk = "text-neutral-900/80 dark:text-neutral-100/80";
const statusWarn = "text-[oklch(49%_0.1_68)] dark:text-[oklch(80%_0.13_68)]";
const statusFail = "text-[oklch(51%_0.18_26)] dark:text-[oklch(76%_0.14_26)]";
const arcLine = "flex h-lh shrink-0 items-center";
const runningArc =
  "inline-block size-2.5 shrink-0 rounded-full border border-current border-t-transparent animate-spin motion-reduce:animate-none";
const avatar =
  "relative inline-flex size-8 shrink-0 overflow-hidden rounded-full select-none";
const avatarFallback =
  "flex size-full items-center justify-center rounded-[inherit] border border-neutral-900/12 dark:border-neutral-100/14 bg-white dark:bg-neutral-900 text-[12px]/[16px] font-[450] tabular-nums text-neutral-900 dark:text-neutral-100";
const frame =
  "relative flex min-w-0 flex-col overflow-hidden rounded-[var(--rb-r-lg,10px)] border border-neutral-900/10 dark:border-neutral-100/14 bg-white dark:bg-neutral-900 text-neutral-900 dark:text-neutral-100";
const statGroup =
  "@container rounded-[var(--rb-r-lg,10px)] border border-neutral-900/10 dark:border-neutral-100/14 bg-white dark:bg-neutral-900";
const statGrid =
  "grid grid-cols-2 overflow-hidden [&>:last-child:nth-child(odd)]:col-span-full *:-mt-px *:-ms-px *:border-t *:border-s *:border-neutral-900/8 @md:grid-flow-col @md:grid-cols-none @md:auto-cols-fr @md:[&>:last-child:nth-child(odd)]:col-auto dark:*:border-neutral-100/8";
const statCell = "flex min-w-0 flex-col gap-2 px-4 py-3";
const statLabel =
  "text-[14px]/[16px] font-[450] text-neutral-900/80 dark:text-neutral-100/80";
const statValue =
  "flex min-w-0 flex-wrap items-baseline gap-x-1 text-[32px]/[36px] font-[450] tabular-nums text-neutral-900 dark:text-neutral-100";
const statDescription =
  "text-[13px]/[18px] text-neutral-900/66 dark:text-neutral-100/66";
const menuPopup =
  "min-w-48 max-w-[min(480px,calc(100vw-2rem))] overflow-x-hidden overflow-y-auto overscroll-contain rounded-[var(--rb-r-lg,10px)] border border-neutral-900/10 dark:border-neutral-100/14 bg-white dark:bg-neutral-900 p-1 text-neutral-900 dark:text-neutral-100 outline-none shadow-[0_12px_24px_-12px_rgb(0_0_0/0.2)] dark:shadow-[0_12px_24px_-12px_rgb(0_0_0/0.6)]";
const menuItem =
  "relative flex min-h-8 w-full cursor-default items-center gap-2 rounded-[var(--rb-r-sm,6px)] px-2 py-1.5 text-start text-[14px]/[16px] font-[450] text-neutral-900 outline-none select-none [&_svg]:shrink-0 [&_svg]:text-neutral-900/80 hover:bg-neutral-900/5 focus-visible:bg-neutral-900/5 data-[highlighted]:bg-neutral-900/5 aria-selected:bg-neutral-900/9 aria-disabled:cursor-not-allowed aria-disabled:text-neutral-900/40 dark:text-neutral-100 dark:[&_svg]:text-neutral-100/80 dark:hover:bg-neutral-100/5 dark:focus-visible:bg-neutral-100/5 dark:data-[highlighted]:bg-neutral-100/5 dark:aria-selected:bg-neutral-100/9 dark:aria-disabled:text-neutral-100/40";
const overlayEnter =
  "transition-opacity duration-[160ms] ease-[cubic-bezier(0.2,0,0,1)] starting:opacity-0 motion-reduce:transition-none";
const sidebarSurface =
  "border-e border-neutral-900/8 bg-white dark:border-neutral-100/8 dark:bg-neutral-900";
const navItem =
  "flex h-8 w-full min-w-0 cursor-pointer items-center gap-2 rounded-[var(--rb-r-sm,6px)] px-2 text-start text-[14px]/[16px] font-[450] text-neutral-900/80 transition-[background-color,color] duration-[120ms] ease-[cubic-bezier(0.2,0,0,1)] [&_svg]:shrink-0 hover:bg-neutral-900/5 hover:text-neutral-900 aria-[current=page]:bg-neutral-900/9 aria-[current=page]:text-neutral-900 focus-visible:outline-2 focus-visible:-outline-offset-2 focus-visible:outline-[var(--rb-accent,oklch(20.5%_0_0))] dark:focus-visible:outline-[var(--rb-accent,oklch(100%_0_0))] dark:text-neutral-100/80 dark:hover:bg-neutral-100/5 dark:hover:text-neutral-100 dark:aria-[current=page]:bg-neutral-100/9 dark:aria-[current=page]:text-neutral-100";
const navCount =
  "ms-auto text-[12px]/[16px] font-[450] tabular-nums text-neutral-900/66 dark:text-neutral-100/66";
const navGroupLabel =
  "px-2 pt-4 pb-1 text-[12px]/[16px] font-normal tabular-nums text-neutral-900/66 dark:text-neutral-100/66";
const topBar =
  "border-b border-neutral-900/8 bg-white dark:border-neutral-100/8 dark:bg-neutral-900";
const breadcrumbList =
  "flex min-w-0 flex-wrap items-center gap-x-2 gap-y-1 text-[14px]/[16px] font-[450] text-neutral-900/80 dark:text-neutral-100/80";
const breadcrumbLink =
  "rounded-[var(--rb-r-sm,6px)] hover:text-neutral-900 focus-visible:outline-2 focus-visible:outline-offset-2 focus-visible:outline-[var(--rb-accent,oklch(20.5%_0_0))] dark:focus-visible:outline-[var(--rb-accent,oklch(100%_0_0))] dark:hover:text-neutral-100";
const breadcrumbCurrent = "text-neutral-900 dark:text-neutral-100";
const breadcrumbSeparator =
  "text-neutral-900/66 dark:text-neutral-100/66 select-none";
const disclosureCaret =
  "shrink-0 text-neutral-900/66 dark:text-neutral-100/66 transition-transform duration-[120ms] ease-[cubic-bezier(0.2,0,0,1)] motion-reduce:transition-none group-aria-expanded:rotate-90 rtl:-scale-x-100 rtl:group-aria-expanded:-rotate-90";
const table =
  "w-full border-separate border-spacing-0 text-start text-[14px]/[20px]";
const tableHead =
  "h-8 border-b border-neutral-900/8 px-3 [:where(&)]:text-start align-middle text-[12px]/[16px] font-normal tabular-nums whitespace-nowrap text-neutral-900/66 dark:text-neutral-100/66 first:ps-4 last:pe-4 dark:border-neutral-100/8";
const tableRow =
  "group transition-[background-color] duration-[120ms] ease-[cubic-bezier(0.2,0,0,1)] hover:not-aria-selected:bg-neutral-900/5 aria-selected:bg-neutral-900/9 dark:hover:not-aria-selected:bg-neutral-100/5 dark:aria-selected:bg-neutral-100/9";
const tableCell =
  "h-10 border-b border-neutral-900/8 px-3 align-middle whitespace-nowrap text-neutral-900 dark:text-neutral-100 group-last:border-b-0 first:ps-4 last:pe-4 dark:border-neutral-100/8";
const numericCell = "text-end tabular-nums";
const fadeTopOnPaper =
  "bg-linear-to-b from-white to-transparent transition-opacity duration-[120ms] ease-[cubic-bezier(0.2,0,0,1)] dark:from-neutral-900";
const fadeTopOnTray =
  "bg-linear-to-b from-white to-transparent transition-opacity duration-[120ms] ease-[cubic-bezier(0.2,0,0,1)] dark:from-neutral-900";
const fadeBottomOnPaper =
  "bg-linear-to-t from-white to-transparent transition-opacity duration-[120ms] ease-[cubic-bezier(0.2,0,0,1)] dark:from-neutral-900";
const fadeBottomOnTray =
  "bg-linear-to-t from-white to-transparent transition-opacity duration-[120ms] ease-[cubic-bezier(0.2,0,0,1)] dark:from-neutral-900";

const shipmentViews = [
  { label: "In transit", current: true },
  { label: "Awaiting pickup", current: false },
  { label: "Delivered", current: false },
  { label: "Cancelled", current: false },
];

const facilities = [
  { name: "Newark distribution centre", needsAttention: false },
  { name: "Memphis sortation hub", needsAttention: false },
  { name: "Fresno cross-dock", needsAttention: true },
  { name: "Laredo border yard", needsAttention: false },
  { name: "Rotterdam gateway", needsAttention: false },
];

const footerLinks: { label: string; icon: IconSvgElement }[] = [
  { label: "Workspace settings", icon: Settings01Icon },
  { label: "Invite teammate", icon: UserAdd01Icon },
  { label: "Documentation", icon: BookOpen01Icon },
];

const accountMenu: { label: string; icon: IconSvgElement }[] = [
  { label: "Account settings", icon: Settings01Icon },
  { label: "Notification preferences", icon: BellIcon },
  { label: "Keyboard shortcuts", icon: CommandIcon },
  { label: "Sign out", icon: Logout03Icon },
];

const metrics = [
  { label: "On-time delivery", value: "94.2%", delta: "+1.8 pts vs last week" },
  { label: "Shipments in transit", value: "1,284", delta: "+96 vs last week" },
  {
    label: "Average transit time",
    value: "3.4 days",
    delta: "\u22120.2 days vs last week",
  },
  { label: "Open claims", value: "6", delta: "+2 vs last week" },
];

type Status = "In transit" | "Awaiting pickup" | "Delivered" | "Held";

type Shipment = {
  reference: string;
  consignee: string;
  carrier: string | null;
  status: Status;
  eta: string;
  value: string;
};

const shipments: Shipment[] = [
  {
    reference: "SHP-40912",
    consignee: "Brightwater Municipal Utilities District",
    carrier: "Ardent Freightways",
    status: "In transit",
    eta: "Aug 11",
    value: "$42,180",
  },
  {
    reference: "SHP-40908",
    consignee: "Kettleworth Foods",
    carrier: "Novara Lines",
    status: "In transit",
    eta: "Aug 11",
    value: "$8,940",
  },
  {
    reference: "SHP-40901",
    consignee: "Halverson Marine Supply",
    carrier: "Ardent Freightways",
    status: "Held",
    eta: "Aug 13",
    value: "$17,620",
  },
  {
    reference: "SHP-40897",
    consignee: "Pinegrove Cabinetry",
    carrier: null,
    status: "Awaiting pickup",
    eta: "Aug 12",
    value: "$3,410",
  },
  {
    reference: "SHP-40892",
    consignee: "Corsair Metalworks",
    carrier: "Trellis Logistics",
    status: "In transit",
    eta: "Aug 12",
    value: "$26,750",
  },
  {
    reference: "SHP-40886",
    consignee: "Delacroix Paper",
    carrier: "Novara Lines",
    status: "In transit",
    eta: "Aug 13",
    value: "$6,205",
  },
  {
    reference: "SHP-40881",
    consignee: "Oakhaven Brewing",
    carrier: "Trellis Logistics",
    status: "Delivered",
    eta: "Aug 8",
    value: "$11,340",
  },
  {
    reference: "SHP-40877",
    consignee: "Stellamar Seafood",
    carrier: "Ardent Freightways",
    status: "In transit",
    eta: "Aug 14",
    value: "$19,880",
  },
  {
    reference: "SHP-40870",
    consignee: "Vandergrift Tooling",
    carrier: "Meridian Carriers",
    status: "Awaiting pickup",
    eta: "Aug 14",
    value: "$4,960",
  },
  {
    reference: "SHP-40864",
    consignee: "Cloudbank Textiles",
    carrier: "Novara Lines",
    status: "In transit",
    eta: "Aug 15",
    value: "$9,275",
  },
  {
    reference: "SHP-40859",
    consignee: "Rowanberry Organics",
    carrier: "Trellis Logistics",
    status: "Delivered",
    eta: "Aug 9",
    value: "$2,830",
  },
  {
    reference: "SHP-40851",
    consignee: "Ferris Point Aggregates",
    carrier: "Meridian Carriers",
    status: "In transit",
    eta: "Aug 15",
    value: "$31,470",
  },
  {
    reference: "SHP-40846",
    consignee: "Windhollow Instruments",
    carrier: "Ardent Freightways",
    status: "In transit",
    eta: "Aug 16",
    value: "$7,690",
  },
  {
    reference: "SHP-40840",
    consignee: "Juniper Hollow Distillery",
    carrier: "Meridian Carriers",
    status: "In transit",
    eta: "Aug 16",
    value: "$5,120",
  },
];

const statusTone: Record<Status, string> = {
  "In transit": statusRunning,
  "Awaiting pickup": statusQueued,
  Delivered: statusOk,
  Held: statusFail,
};

function StatusCell({ status }: { status: Status }) {
  return (
    <span className={cx(statusWord, statusTone[status], "whitespace-nowrap")}>
      {status === "In transit" && (
        <span className={arcLine}>
          <span aria-hidden="true" className={runningArc} />
        </span>
      )}
      {status}
    </span>
  );
}

function SidebarBody({ onClose }: { onClose?: () => void }) {
  const {
    ref: navRef,
    edges: navEdges,
    onScroll: onNavScroll,
  } = useScrollFade<HTMLElement>();
  const [footer, setFooter] = useState<HTMLDivElement | null>(null);

  return (
    <>
      <div className="flex h-14 shrink-0 items-center gap-2.5 ps-3 pe-2">
        <span aria-hidden="true" className={cx(brandMark, "size-8", typeLabel)}>
          O
        </span>
        <div className="min-w-0 flex-1">
          <p className={cx(typeLabel, "truncate")}>Overland</p>
          <p className={cx(typeCaption, text3, "truncate")}>
            Freight operations
          </p>
        </div>
        {onClose ? (
          <button
            type="button"
            aria-label="Close navigation"
            onClick={onClose}
            className={cx(ghostButton, iconButtonMd)}
          >
            <HugeiconsIcon
              icon={Cancel01Icon}
              size={16}
              strokeWidth={1.8}
              aria-hidden="true"
            />
          </button>
        ) : (
          <button
            type="button"
            aria-label="Workspace options"
            className={cx(ghostButton, iconButtonMd)}
          >
            <HugeiconsIcon
              icon={MoreHorizontalIcon}
              size={16}
              strokeWidth={1.8}
              aria-hidden="true"
            />
          </button>
        )}
      </div>

      <div className="relative min-h-0 flex-1">
        <nav
          ref={navRef}
          onScroll={onNavScroll}
          aria-label="Primary"
          className="h-full overflow-y-auto px-2 pb-3"
        >
          <div>
            <p className={navGroupLabel}>Operations</p>
            <ul className="space-y-0.5">
              <li>
                <a href="#dispatch-board" className={navItem}>
                  <HugeiconsIcon
                    icon={GridViewIcon}
                    size={16}
                    strokeWidth={1.8}
                    aria-hidden="true"
                  />
                  <span className="min-w-0 flex-1 truncate">
                    Dispatch board
                  </span>
                </a>
              </li>

              <Collapsible render={<li />} defaultOpen>
                <CollapsibleTrigger className={cx(navItem, "group")}>
                  <HugeiconsIcon
                    icon={DeliveryTruck01Icon}
                    size={16}
                    strokeWidth={1.8}
                    aria-hidden="true"
                  />
                  <span className="min-w-0 flex-1 truncate text-start">
                    Shipments
                  </span>
                  <span className="flex shrink-0">
                    <HugeiconsIcon
                      icon={ArrowRight01Icon}
                      size={12}
                      strokeWidth={1.8}
                      aria-hidden="true"
                      className={disclosureCaret}
                    />
                  </span>
                </CollapsibleTrigger>
                <CollapsiblePanel
                  render={<ul />}
                  className="space-y-0.5 pt-0.5"
                >
                  {shipmentViews.map((view) => (
                    <li key={view.label}>
                      <a
                        href="#shipments"
                        aria-current={view.current ? "page" : undefined}
                        className={cx(navItem, "ps-8")}
                      >
                        <span className="min-w-0 flex-1 truncate">
                          {view.label}
                        </span>
                      </a>
                    </li>
                  ))}
                </CollapsiblePanel>
              </Collapsible>

              <li>
                <a href="#claims" className={navItem}>
                  <HugeiconsIcon
                    icon={FileExclamationPointIcon}
                    size={16}
                    strokeWidth={1.8}
                    aria-hidden="true"
                  />
                  <span className="min-w-0 flex-1 truncate">Claims</span>
                  <span className={cx(navCount, "shrink-0")}>
                    <bdi>6</bdi>
                  </span>
                </a>
              </li>

              <li>
                <a href="#carriers" className={navItem}>
                  <HugeiconsIcon
                    icon={Building03Icon}
                    size={16}
                    strokeWidth={1.8}
                    aria-hidden="true"
                  />
                  <span className="min-w-0 flex-1 truncate">Carriers</span>
                </a>
              </li>
            </ul>
          </div>

          <div>
            <p className={navGroupLabel}>Facilities</p>
            <ul className="space-y-0.5">
              {facilities.map((facility) => (
                <li key={facility.name}>
                  <a href="#facilities" className={cx(navItem, "ps-8")}>
                    <span
                      dir="auto"
                      className="min-w-0 flex-1 truncate rtl:text-right"
                    >
                      {facility.name}
                    </span>
                    {facility.needsAttention && (
                      <span
                        className={cx(statusWordSm, statusWarn, "shrink-0")}
                      >
                        Warning
                        <span className="sr-only">, nearing capacity</span>
                      </span>
                    )}
                  </a>
                </li>
              ))}
            </ul>
          </div>
        </nav>
        <div
          aria-hidden="true"
          className={cx(
            fadeTopOnTray,
            "pointer-events-none absolute inset-x-0 top-0 h-8",
            navEdges.start ? "opacity-100" : "opacity-0",
          )}
        />
        <div
          aria-hidden="true"
          className={cx(
            fadeBottomOnTray,
            "pointer-events-none absolute inset-x-0 bottom-0 h-8",
            navEdges.end ? "opacity-100" : "opacity-0",
          )}
        />
      </div>

      <div
        ref={setFooter}
        className={cx(ruleTop, "relative shrink-0 space-y-0.5 p-2")}
      >
        {footerLinks.map(({ label, icon }) => (
          <a key={label} href="#workspace" className={navItem}>
            <HugeiconsIcon
              icon={icon}
              size={16}
              strokeWidth={1.8}
              aria-hidden="true"
            />
            <span className="min-w-0 flex-1 truncate">{label}</span>
          </a>
        ))}

        <Menu>
          <MenuTrigger
            className={cx(
              ghostButtonMuted,
              buttonLg,
              "group mt-1 w-full gap-2.5 ps-1 pe-2 text-start",
            )}
          >
            <span aria-hidden="true" className={avatar}>
              <span className={avatarFallback}>DO</span>
            </span>
            <span className="min-w-0 flex-1">
              <span
                dir="auto"
                className={cx(
                  typeLabel,
                  text1,
                  "block truncate rtl:text-right",
                )}
              >
                Devon Okafor
              </span>
              <span className={cx(typeCaption, text3, "block truncate")}>
                Dispatch lead
              </span>
            </span>
            <HugeiconsIcon
              icon={ArrowDown01Icon}
              size={16}
              strokeWidth={1.8}
              aria-hidden="true"
              className="shrink-0 group-data-open:rotate-180"
            />
          </MenuTrigger>

          <MenuContent
            aria-label="Account"
            anchor={footer}
            side="top"
            align="center"
            sideOffset={-4}
            className={cx(
              menuPopup,
              overlayEnter,
              "z-30 w-[calc(var(--anchor-width)-1rem)] data-ending-style:opacity-0",
            )}
          >
            {accountMenu.map(({ label, icon }) => (
              <MenuItem key={label} value={label} className={menuItem}>
                <HugeiconsIcon
                  icon={icon}
                  size={16}
                  strokeWidth={1.8}
                  aria-hidden="true"
                />
                <span className="truncate">{label}</span>
              </MenuItem>
            ))}
          </MenuContent>
        </Menu>
      </div>
    </>
  );
}

export default function AppShell1() {
  const [drawerOpen, setDrawerOpen] = useState(false);
  const [autoOpened, setAutoOpened] = useState(false);
  const {
    ref: contentRef,
    edges: contentEdges,
    onScroll: onContentScroll,
  } = useScrollFade<HTMLElement>();
  const rootRef = useRef<HTMLDivElement>(null);

  useEffect(() => {
    const frame = requestAnimationFrame(() => {
      const view = rootRef.current?.ownerDocument.defaultView ?? window;
      if (view.matchMedia("(max-width: 1023px)").matches) {
        setAutoOpened(true);
        setDrawerOpen(true);
      }
    });
    return () => cancelAnimationFrame(frame);
  }, []);

  return (
    <div
      ref={rootRef}
      className={cx(
        canvas,
        text1,
        "relative flex h-full min-h-[720px] w-full overflow-hidden",
      )}
    >
      <aside
        className={cx(sidebarSurface, "hidden w-64 shrink-0 flex-col lg:flex")}
      >
        <SidebarBody />
      </aside>

      <Dialog
        open={drawerOpen}
        onOpenChange={(next) => {
          if (next) setAutoOpened(false);
          setDrawerOpen(next);
        }}
        modal="trap-focus"
        closeOnOutsidePress
      >
        <div className={cx(pageFog, "flex min-w-0 flex-1 flex-col")}>
          <header
            className={cx(
              topBar,
              "flex h-14 shrink-0 items-center gap-3 px-4 sm:px-6",
            )}
          >
            <DialogTrigger
              aria-label="Open navigation"
              className={cx(ghostButton, iconButtonMd, "lg:hidden")}
            >
              <HugeiconsIcon
                icon={Menu01Icon}
                size={16}
                strokeWidth={1.8}
                aria-hidden="true"
              />
            </DialogTrigger>

            <nav aria-label="Breadcrumb" className="min-w-0 flex-1">
              <ol className={breadcrumbList}>
                <li className="hidden items-center gap-1.5 sm:flex">
                  <a href="#operations" className={breadcrumbLink}>
                    Operations
                  </a>
                  <span aria-hidden="true" className={breadcrumbSeparator}>
                    /
                  </span>
                </li>
                <li className="flex shrink-0 items-center gap-1.5">
                  <a href="#shipments" className={breadcrumbLink}>
                    Shipments
                  </a>
                  <span aria-hidden="true" className={breadcrumbSeparator}>
                    /
                  </span>
                </li>
                <li className="min-w-0">
                  <span
                    aria-current="page"
                    className={cx(breadcrumbCurrent, "block truncate")}
                  >
                    In transit
                  </span>
                </li>
              </ol>
            </nav>

            <label className="relative hidden w-56 shrink-0 md:block">
              <span className="sr-only">Search shipments</span>
              <span className={cx(inputBox, fieldMd)}>
                <span data-affix className={inputAffix}>
                  <HugeiconsIcon
                    icon={Search01Icon}
                    size={16}
                    strokeWidth={1.8}
                    aria-hidden="true"
                  />
                </span>
                <input
                  type="search"
                  placeholder="Search shipments"
                  className={cx(
                    inputControl,
                    "[unicode-bidi:plaintext] placeholder:[unicode-bidi:plaintext] rtl:text-right",
                  )}
                />
              </span>
            </label>

            <button
              type="button"
              aria-label="Book shipment"
              className={cx(primaryButton, buttonMd)}
            >
              <HugeiconsIcon
                icon={Add01Icon}
                size={16}
                strokeWidth={1.8}
                aria-hidden="true"
              />
              <span className="hidden sm:inline">Book shipment</span>
            </button>
          </header>

          <div className="flex min-h-0 flex-1 flex-col p-2">
            <div className={cx(frame, "min-h-0 flex-1")}>
              <main
                ref={contentRef}
                onScroll={onContentScroll}
                className="min-h-0 flex-1 overflow-y-auto"
              >
                <div className="p-4">
                  <div className={statGroup}>
                    <div className={statGrid}>
                      {metrics.map((metric) => (
                        <div key={metric.label} className={statCell}>
                          <p className={statLabel}>{metric.label}</p>
                          <p className={statValue}>
                            <bdi>{metric.value}</bdi>
                          </p>
                          <p className={cx(statDescription, "mt-auto")}>
                            <bdi>{metric.delta}</bdi>
                          </p>
                        </div>
                      ))}
                    </div>
                  </div>
                </div>

                <div className="flex h-9 items-center justify-between gap-3 px-4">
                  <h2 className={cx(typeLabel, "min-w-0 truncate")}>
                    Active shipments
                  </h2>
                  <span className={cx(typeCaption, text3, "shrink-0")}>
                    <bdi>14 of 1,284</bdi>
                  </span>
                </div>

                <table className={cx(table, "hidden table-fixed md:table")}>
                  <caption className="sr-only">
                    Shipments currently in transit
                  </caption>
                  <thead>
                    <tr>
                      <th scope="col" className={cx(tableHead, "h-9 w-[11%]")}>
                        Reference
                      </th>
                      <th scope="col" className={cx(tableHead, "h-9 w-[22%]")}>
                        Consignee
                      </th>
                      <th
                        scope="col"
                        className={cx(
                          tableHead,
                          "hidden h-9 w-[24%] lg:table-cell",
                        )}
                      >
                        Carrier
                      </th>
                      <th scope="col" className={cx(tableHead, "h-9 w-[16%]")}>
                        Status
                      </th>
                      <th
                        scope="col"
                        className={cx(tableHead, numericCell, "h-9 w-[11%]")}
                      >
                        ETA
                      </th>
                      <th
                        scope="col"
                        className={cx(tableHead, numericCell, "h-9 w-[16%]")}
                      >
                        Value
                      </th>
                    </tr>
                  </thead>
                  <tbody>
                    {shipments.map((shipment) => (
                      <tr
                        key={shipment.reference}
                        className={cx(tableRow, "h-11")}
                      >
                        <td className={tableCell}>
                          <span className={cx(typeCodeSm, text2)}>
                            <bdi>{shipment.reference}</bdi>
                          </span>
                        </td>
                        <td className={tableCell}>
                          <span
                            dir="auto"
                            className={cx(
                              typeLabel,
                              "block truncate rtl:text-right",
                            )}
                          >
                            {shipment.consignee}
                          </span>
                        </td>
                        <td className={cx(tableCell, "hidden lg:table-cell")}>
                          {shipment.carrier && (
                            <span
                              dir="auto"
                              className={cx(
                                text2,
                                "block truncate rtl:text-right",
                              )}
                            >
                              {shipment.carrier}
                            </span>
                          )}
                        </td>
                        <td className={tableCell}>
                          <StatusCell status={shipment.status} />
                        </td>
                        <td className={cx(tableCell, numericCell)}>
                          <bdi className={text2}>{shipment.eta}</bdi>
                        </td>
                        <td className={cx(tableCell, numericCell)}>
                          <bdi>{shipment.value}</bdi>
                        </td>
                      </tr>
                    ))}
                  </tbody>
                </table>

                <ul className="space-y-2 px-4 pb-4 md:hidden">
                  {shipments.map((shipment) => (
                    <li key={shipment.reference} className={cx(frame, "p-4")}>
                      <div className="flex items-start justify-between gap-3">
                        <p
                          dir="auto"
                          className={cx(
                            typeLabel,
                            "min-w-0 flex-1 truncate rtl:text-right",
                          )}
                        >
                          {shipment.consignee}
                        </p>
                        <span
                          className={cx(typeBodySm, "shrink-0 tabular-nums")}
                        >
                          <bdi>{shipment.value}</bdi>
                        </span>
                      </div>
                      <div className="mt-2 flex items-center justify-between gap-3">
                        <StatusCell status={shipment.status} />
                        <span className={cx(typeCodeSm, text3, "shrink-0")}>
                          <bdi>{shipment.reference}</bdi>
                        </span>
                      </div>
                      <div className="mt-1 flex items-center justify-between gap-3">
                        <span
                          dir="auto"
                          className={cx(
                            typeCaption,
                            text3,
                            "min-w-0 truncate rtl:text-right",
                          )}
                        >
                          {shipment.carrier}
                        </span>
                        <span className={cx(typeCaption, text3, "shrink-0")}>
                          <bdi>{shipment.eta}</bdi>
                        </span>
                      </div>
                    </li>
                  ))}
                </ul>
              </main>
              <div
                aria-hidden="true"
                className={cx(
                  fadeTopOnPaper,
                  "pointer-events-none absolute inset-x-0 top-0 h-8",
                  contentEdges.start ? "opacity-100" : "opacity-0",
                )}
              />
              <div
                aria-hidden="true"
                className={cx(
                  fadeBottomOnPaper,
                  "pointer-events-none absolute inset-x-0 bottom-0 h-8",
                  contentEdges.end ? "opacity-100" : "opacity-0",
                )}
              />
            </div>
          </div>
        </div>

        <DialogBackdrop
          className={cx(
            backdrop,
            overlayEnter,
            "absolute inset-0 z-30 cursor-pointer data-ending-style:opacity-0 lg:hidden",
          )}
        />
        <DialogContent
          inline
          render={<aside />}
          aria-label="Navigation"
          initialFocus={autoOpened ? "none" : "auto"}
          className={cx(
            sidebarSurface,
            overlayShadow,
            overlayEnter,
            "absolute inset-y-0 start-0 z-40 flex w-72 max-w-[85%] flex-col data-ending-style:opacity-0 lg:hidden",
          )}
        >
          <SidebarBody onClose={() => setDrawerOpen(false)} />
        </DialogContent>
      </Dialog>
    </div>
  );
}
