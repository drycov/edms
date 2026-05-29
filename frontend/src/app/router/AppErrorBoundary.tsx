import type { ReactNode } from "react";
import { Component } from "react";
import { AppFallback } from "./AppFallback";

type Props = {
  children: ReactNode;
};

type State = {
  hasError: boolean;
};

export class AppErrorBoundary extends Component<Props, State> {
  public state: State = {
    hasError: false
  };

  static getDerivedStateFromError(): State {
    return { hasError: true };
  }

  override componentDidCatch(error: unknown, errorInfo: unknown) {
    // TODO: integrate with logging/telemetry service
    // eslint-disable-next-line no-console
    console.error("Uncaught error", error, errorInfo);
  }

  override render(): ReactNode {
    if (this.state.hasError) {
      return <AppFallback />;
    }

    return this.props.children;
  }
}

